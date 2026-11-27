"""Test the audit contract, CLI artifacts, and all teaching scripts."""
from collections import Counter
from contextlib import redirect_stdout, redirect_stderr
import csv
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

from quality_audit.report import publish, render_report, summarize
from quality_audit.rules import (Issue, RULE_VERSION, count_value,
                                 parse_utc, profile, valid_id, validate)
from quality_audit.source import HEADER, Snapshot, read_snapshot

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/batches.csv'
REFERENCE = ROOT / 'outputs'
CUTOFF = '2026-11-20T12:00:00Z'
AS_OF = parse_utc(CUTOFF)
CATALOG = json.loads((ROOT / 'examples/catalog.json').read_text(encoding='ascii'))
GOOD = ('B001', 'L1', '10', '8', '2026-11-19T08:00:00Z', '2026-11-19T09:00:00Z')
EXPECTED = [Issue(3, 'missing', 'passed'), Issue(4, 'invalid_line', 'line'),
            Issue(5, 'passed_gt_checked', 'checked|passed'),
            Issue(6, 'duplicate_id', 'batch_id'), Issue(7, 'duplicate_id', 'batch_id'),
            Issue(7, 'invalid_count', 'passed'), Issue(8, 'late_ingest', 'tested_at|ingested_at'),
            Issue(9, 'reversed_timestamps', 'tested_at|ingested_at'),
            Issue(10, 'invalid_timestamp', 'tested_at'), Issue(11, 'invalid_count', 'checked'),
            Issue(11, 'missing', 'batch_id'), Issue(12, 'after_cutoff', 'tested_at|ingested_at')]


def one(**changes):
    return Snapshot('demo', 0, (tuple(changes.get(key, value)
                                      for key, value in zip(HEADER, GOOD)),))


def cli(*args):
    options = ['-O'] if sys.flags.optimize else []
    return subprocess.run([sys.executable, *options, '-m', 'quality_audit', *map(str, args)],
                          cwd=ROOT, capture_output=True, encoding='ascii', check=False)


class RuleTests(unittest.TestCase):
    def test_valid_id(self):
        self.assertTrue(valid_id('B000'))
        self.assertTrue(valid_id('B999'))

    def test_invalid_id(self):
        for bad in ('b001', 'B01', 'B1000', ' B001', 'B001\n', ''):
            with self.subTest(bad=bad):
                self.assertFalse(valid_id(bad))

    def test_counts_at_boundaries(self):
        for raw, value in [('0', 0), ('0000010', 10), ('999999', 999999), ('1000000', 1000000)]:
            with self.subTest(raw=raw):
                self.assertEqual(count_value(raw), value)

    def test_out_of_domain_counts(self):
        for raw in ('', ' ', '1000001', '00000000', '-1', '+1', '1.0', '1e2', ' 0', '1\n', '\u06f1'):
            with self.subTest(raw=raw):
                self.assertIsNone(count_value(raw))

    def test_utc_leap_day(self):
        self.assertEqual(parse_utc('2024-02-29T00:00:00Z'), datetime(2024, 2, 29, tzinfo=timezone.utc))

    def test_bad_utc_inputs(self):
        for raw in ('2026-02-29T00:00:00Z', '2026-11-31T00:00:00Z',
                    '2026-11-30T24:00:00Z', '2026-11-30T00:00:00+00:00',
                    '2026-11-30T00:00:00', '2026-11-30T00:00:00.1Z', ''):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    parse_utc(raw)

    def test_valid_row(self):
        self.assertEqual(validate(one(), AS_OF), [])

    def test_zero_counts_valid(self):
        self.assertEqual(validate(one(checked='0', passed='0'), AS_OF), [])

    def test_equal_positive_counts(self):
        self.assertEqual(validate(one(checked='8'), AS_OF), [])

    def test_missing_not_invalid_or_relationship_failure(self):
        self.assertEqual(validate(one(passed=''), AS_OF), [Issue(1, 'missing', 'passed')])

    def test_all_missing_fields(self):
        self.assertEqual(validate(one(**dict.fromkeys(HEADER, '')), AS_OF),
                         sorted(Issue(1, 'missing', field) for field in HEADER))

    def test_whitespace_not_missing(self):
        self.assertEqual(validate(one(line=' '), AS_OF), [Issue(1, 'invalid_line', 'line')])

    def test_invalid_id_only(self):
        self.assertEqual(validate(one(batch_id='batch'), AS_OF), [Issue(1, 'invalid_id', 'batch_id')])

    def test_invalid_counts_skip_relationship(self):
        self.assertEqual(validate(one(checked='-1', passed='8.0'), AS_OF),
                         [Issue(1, 'invalid_count', 'checked'), Issue(1, 'invalid_count', 'passed')])

    def test_relationship_failure(self):
        self.assertEqual(validate(one(checked='7'), AS_OF),
                         [Issue(1, 'passed_gt_checked', 'checked|passed')])

    def test_duplicate_flags_all_valid_members(self):
        self.assertEqual(validate(Snapshot('demo', 0, (GOOD, GOOD, GOOD)), AS_OF),
                         [Issue(i, 'duplicate_id', 'batch_id') for i in (1, 2, 3)])

    def test_invalid_ids_are_not_duplicate_keys(self):
        row = ('bad',) + GOOD[1:]
        self.assertEqual(validate(Snapshot('demo', 0, (row, row)), AS_OF),
                         [Issue(i, 'invalid_id', 'batch_id') for i in (1, 2)])

    def test_as_of_must_be_utc(self):
        for raw in (datetime(2026, 11, 20), AS_OF.astimezone(timezone(timedelta(hours=2)))):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    validate(one(), raw)

    def test_equal_to_cutoff(self):
        self.assertEqual(validate(one(tested_at=CUTOFF, ingested_at=CUTOFF), AS_OF), [])

    def test_exactly_at_lag_limit(self):
        self.assertEqual(validate(one(ingested_at='2026-11-20T08:00:00Z'), AS_OF), [])

    def test_one_second_over_lag_limit(self):
        self.assertEqual(validate(one(ingested_at='2026-11-20T08:00:01Z'), AS_OF),
                         [Issue(1, 'late_ingest', 'tested_at|ingested_at')])

    def test_after_cutoff_skips_lag_even_if_long_delay(self):
        self.assertEqual(validate(one(ingested_at='2026-11-20T12:00:01Z'), AS_OF),
                         [Issue(1, 'after_cutoff', 'tested_at|ingested_at')])

    def test_after_cutoff_and_reversal_can_coexist(self):
        self.assertEqual(validate(one(tested_at='2026-11-20T14:00:00Z',
                                      ingested_at='2026-11-20T13:00:00Z'), AS_OF),
                         [Issue(1, 'after_cutoff', 'tested_at|ingested_at'),
                          Issue(1, 'reversed_timestamps', 'tested_at|ingested_at')])

    def test_invalid_timestamp_skips_time_pair_rules(self):
        self.assertEqual(validate(one(tested_at='not-a-date'), AS_OF),
                         [Issue(1, 'invalid_timestamp', 'tested_at')])

    def test_valid_future_timestamp_even_if_other_time_invalid(self):
        self.assertEqual(validate(one(tested_at='not-a-date', ingested_at='2026-11-20T12:00:01Z'), AS_OF),
                         [Issue(1, 'after_cutoff', 'tested_at|ingested_at'),
                          Issue(1, 'invalid_timestamp', 'tested_at')])

    def test_reference_findings_in_stable_order(self):
        self.assertEqual(validate(read_snapshot(SOURCE), AS_OF), EXPECTED)

    def test_later_cutoff_only_removes_after_cutoff_in_reference(self):
        self.assertEqual(validate(read_snapshot(SOURCE), parse_utc('2026-11-20T14:00:00Z')),
                         [item for item in EXPECTED if item.rule != 'after_cutoff'])


class SourceTests(unittest.TestCase):
    def sample(self, content):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / 'input.csv'
        path.write_bytes(content)
        return path

    def test_exact_bytes_and_size(self):
        raw = SOURCE.read_bytes()
        data = read_snapshot(SOURCE)
        self.assertEqual(data.digest, sha256(raw).hexdigest())
        self.assertEqual(data.size_bytes, len(raw))
        self.assertEqual(len(data.rows), 12)
        self.assertEqual(data.rows[1][2:4], ('0', '0'))
        self.assertEqual(data.rows[2][3], '')

    def test_no_header_or_bad_header(self):
        for raw in (b'', b'id,line\n', (','.join(reversed(HEADER)) + '\n').encode('ascii')):
            with self.subTest(raw=raw):
                with self.assertRaisesRegex(ValueError, 'Unexpected CSV header'):
                    read_snapshot(self.sample(raw))

    def test_bom_is_not_in_contract(self):
        with self.assertRaisesRegex(ValueError, 'Unexpected CSV header'):
            read_snapshot(self.sample(b'\xef\xbb\xbf' + SOURCE.read_bytes()))

    def test_wrong_field_counts(self):
        header = (','.join(HEADER) + '\n').encode('ascii')
        for row in (b'B001,L1\n', b'B001,L1,0,0,a,b,c\n', b'\n'):
            with self.subTest(row=row):
                with self.assertRaisesRegex(ValueError, 'Record 1: wrong field count'):
                    read_snapshot(self.sample(header + row))

    def test_malformed_quotes(self):
        with self.assertRaisesRegex(ValueError, 'Malformed CSV'):
            read_snapshot(self.sample(SOURCE.read_bytes() + b'B012,"unterminated\n'))

    def test_bad_encoding(self):
        with self.assertRaises(UnicodeDecodeError):
            read_snapshot(self.sample(SOURCE.read_bytes() + b'\xff'))

    def test_newline_inside_quoted_field_keeps_record_number(self):
        raw = (','.join(HEADER) + '\r\n' + ','.join(GOOD) + '\r\n').encode('ascii')
        data = read_snapshot(self.sample(raw + b'B002,"L1\r\nL2",1,1,2026-11-19T08:00:00Z,2026-11-19T08:00:00Z\r\n'))
        self.assertEqual(data.rows[1][1], 'L1\r\nL2')
        self.assertEqual(validate(data, AS_OF), [Issue(2, 'invalid_line', 'line')])

    def test_header_only(self):
        data = read_snapshot(self.sample((','.join(HEADER) + '\n').encode('ascii')))
        self.assertEqual(data.rows, ())
        self.assertEqual(validate(data, AS_OF), [])
        self.assertEqual([r['blank'] for r in profile(data)], [0] * 6)

    def test_profile_tracks_nonblank_raw(self):
        data = read_snapshot(SOURCE)
        records = {r['field']: r for r in profile(data)}
        self.assertEqual(tuple(records), HEADER)
        self.assertEqual(records['line']['distinct_nonblank_raw'], 3)
        self.assertEqual(records['passed'], {'field': 'passed', 'rows': 12,
                                            'blank': 1, 'distinct_nonblank_raw': 10})


class ReportTests(unittest.TestCase):
    def test_reference_metrics(self):
        self.assertEqual(summarize(read_snapshot(SOURCE), EXPECTED),
                         {'rows': 12, 'flagged_rows': 10, 'unflagged_rows': 2, 'findings': 12})

    def test_empty_summary_not_a_percentage(self):
        report = render_report(Snapshot('demo', 0, ()), [], AS_OF)
        self.assertIn('Rows: 0', report)
        self.assertTrue(report.endswith('Findings by rule:\nNone'))
        self.assertNotIn('%', report)

    def test_cli_requires_explicit_cutoff(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'missing-cutoff'
            result = cli(SOURCE, '--out-dir', target)
            self.assertEqual(result.returncode, 2)
            self.assertIn('--as-of', result.stderr)
            self.assertFalse(target.exists())

    def test_cli_invalid_cutoff_no_artifacts(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'wrong-cutoff'
            result = cli(SOURCE, '--out-dir', target, '--as-of', '2026-11-20T12:00:00')
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, '')
            self.assertIn('Error: Use UTC format', result.stderr)
            self.assertFalse(target.exists())

    def test_bad_input_no_artifacts(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            source = base / 'bad.csv'
            source.write_bytes(b'anything\n')
            result = cli(source, '--out-dir', base / 'never', '--as-of', CUTOFF)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, '')
            self.assertIn('Unexpected CSV header', result.stderr)
            self.assertFalse((base / 'never').exists())

    def test_existing_target_is_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            marker = target / 'original.txt'
            marker.write_bytes(b'original')
            with self.assertRaises(FileExistsError):
                publish(SOURCE, target, AS_OF)
            self.assertEqual(list(target.iterdir()), [marker])
            self.assertEqual(marker.read_bytes(), b'original')

    def test_source_as_output_is_rejected(self):
        before = SOURCE.read_bytes()
        with self.assertRaises(FileExistsError):
            publish(SOURCE, SOURCE, AS_OF)
        self.assertEqual(SOURCE.read_bytes(), before)

    def test_cli_and_all_four_outputs_match_reference(self):
        before = SOURCE.read_bytes()
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'new-audit'
            result = cli(SOURCE, '--out-dir', target, '--as-of', CUTOFF)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, '')
            self.assertEqual(result.stdout, (REFERENCE / 'report.txt').read_text())
            self.assertEqual(sorted(p.name for p in target.iterdir()),
                             ['issues.csv', 'lineage.json', 'profile.csv', 'report.txt'])
            for path in target.iterdir():
                self.assertEqual(path.read_bytes(), (REFERENCE / path.name).read_bytes(), path.name)
                self.assertTrue(path.read_bytes().isascii())
            self.assertEqual(list(Path(folder).iterdir()), [target])
        self.assertEqual(SOURCE.read_bytes(), before)

    def test_lineage_binds_reference_to_raw(self):
        data = json.loads((REFERENCE / 'lineage.json').read_text())
        raw = SOURCE.read_bytes()
        self.assertEqual(data['source_name'], SOURCE.name)
        self.assertEqual(data['source_sha256'], sha256(raw).hexdigest())
        self.assertEqual(data['source_bytes'], len(raw))
        self.assertEqual(data['audit_as_of'], CUTOFF)
        self.assertEqual(data['rule_version'], RULE_VERSION)
        self.assertEqual(data['action'], 'profile_and_validate_no_source_changes')
        self.assertEqual(data['rows'], data['flagged_rows'] + data['unflagged_rows'])

    def test_findings_csv_schema_and_counts(self):
        with (REFERENCE / 'issues.csv').open(newline='') as stream:
            reader = csv.DictReader(stream)
            self.assertEqual(reader.fieldnames, ['record_no', 'rule', 'field'])
            rows = list(reader)
        self.assertEqual([Issue(int(r['record_no']), r['rule'], r['field']) for r in rows], EXPECTED)
        self.assertEqual(Counter(r['record_no'] for r in rows).most_common(2), [('7', 2), ('11', 2)])

    def test_profile_csv_schema(self):
        with (REFERENCE / 'profile.csv').open(newline='') as stream:
            reader = csv.DictReader(stream)
            self.assertEqual(reader.fieldnames, ['field', 'rows', 'blank', 'distinct_nonblank_raw'])
            rows = list(reader)
        self.assertEqual(rows, [{k: str(v) for k, v in row.items()} for row in profile(read_snapshot(SOURCE))])


class TeachingTests(unittest.TestCase):
    def test_project_and_test_code_ascii(self):
        for folder in ('quality_audit', 'tests'):
            for path in (ROOT / folder).glob('*.py'):
                self.assertTrue(path.read_bytes().isascii(), path)

    def test_catalog_groups(self):
        self.assertEqual([len(CATALOG[g]) for g in ('examples', 'solutions', 'intentional')], [30, 12, 8])
        intentional = CATALOG['intentional']
        self.assertEqual(sum(x['exception'] is not None for x in intentional), 3)
        for item in intentional:
            if item['exception'] is None:
                self.assertNotEqual(item['stdout'], item['correct_stdout'])
                self.assertTrue(item['correct_stdout'].isascii())


def teaching_test(item):
    def test(self):
        source = ROOT / item['file']
        self.assertTrue(source.read_bytes().isascii())
        out, err = StringIO(), StringIO()
        exception = None
        with redirect_stdout(out), redirect_stderr(err):
            try:
                runpy.run_path(str(source), run_name='__main__')
            except Exception as exc:
                exception = type(exc).__name__
                self.assertTrue(str(exc).isascii())
        self.assertEqual(exception, item['exception'])
        self.assertEqual(out.getvalue(), item['stdout'])
        self.assertTrue(out.getvalue().isascii())
        self.assertEqual(err.getvalue(), '')
    return test


for items in CATALOG.values():
    for item in items:
        setattr(TeachingTests, f"test_teaching_{item['id']}", teaching_test(item))


if __name__ == '__main__':
    unittest.main()
