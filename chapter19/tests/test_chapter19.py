import csv
from contextlib import redirect_stdout, redirect_stderr
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from repeat_qc.core import HEADER, fences, measurement, outside, parse, render

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'data/lab_events.csv'
RAW = INPUT.read_bytes()
CATALOG = json.loads((ROOT / 'examples/catalog.json').read_text())
HEAD = ','.join(HEADER) + '\n'


def records(text):
    return list(csv.DictReader(text.splitlines()))


class TeachingScripts(unittest.TestCase):
    pass


def make_test(item):
    def test(self):
        path = ROOT / item['file']
        self.assertTrue(path.read_text().isascii())
        out, err = StringIO(), StringIO()
        kind = None
        with redirect_stdout(out), redirect_stderr(err):
            try:
                runpy.run_path(str(path), run_name='__main__')
            except Exception as exc:
                kind = type(exc).__name__
        self.assertEqual(kind, item['exception'])
        self.assertEqual(out.getvalue(), item['stdout'])
        self.assertEqual(err.getvalue(), '')
        if 'correct_stdout' in item:
            self.assertNotEqual(out.getvalue(), item['correct_stdout'])
    return test


for category in CATALOG.values():
    for item in category:
        setattr(TeachingScripts, 'test_' + item['id'], make_test(item))


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs = render(RAW)
        cls.audit = {r['row_id']: r for r in records(cls.outputs['audit.csv'])}
        cls.base = records(cls.outputs['baseline.csv'])
        cls.comparison = {r['product']: r for r in records(cls.outputs['comparison.csv'])}

    def test_catalog_counts(self):
        self.assertEqual([len(CATALOG[k]) for k in ('examples', 'solutions', 'intentional')], [30, 12, 8])
        self.assertEqual(sum(r['exception'] is not None for r in CATALOG['intentional']), 3)

    def test_zero_preserved(self):
        self.assertEqual(measurement('0'), ('valid', 0.0))

    def test_blank_is_missing(self):
        self.assertEqual(measurement(''), ('missing', None))

    def test_special_tokens_not_numbers(self):
        for s in ('NaN', 'Infinity', ' 7', '1,2', '8e1'):
            with self.subTest(s=s):
                self.assertEqual(measurement(s), ('invalid_token', None))

    def test_physical_domain(self):
        self.assertEqual(measurement('100'), ('valid', 100.0))
        for s in ('-0.00000001', '100.000000000000000001', '123'):
            with self.subTest(s=s):
                self.assertEqual(measurement(s), ('outside_physical_domain', None))

    def test_bad_header(self):
        with self.assertRaisesRegex(ValueError, 'header'):
            parse(b'foo,bar\n')

    def test_bad_csv_quoting(self):
        with self.assertRaises(csv.Error):
            parse((HEAD + 'R1,S1,M,1,A,"7').encode())

    def test_bad_row_width(self):
        with self.assertRaisesRegex(ValueError, 'width'):
            parse((HEAD + 'R1,S1,M,1,A\n').encode())

    def test_repeated_row_id(self):
        with self.assertRaisesRegex(ValueError, 'row_id'):
            parse((HEAD + 'R1,S1,M,1,A,7\n' * 2).encode())

    def test_bad_replicate(self):
        with self.assertRaisesRegex(ValueError, 'key or product'):
            parse((HEAD + 'R1,S1,M,0,A,7\n').encode())

    def test_raw_fields_preserved(self):
        self.assertEqual([{k: r[k] for k in HEADER} for r in self.audit.values()], parse(RAW))
        self.assertEqual(len(self.audit), 20)

    def test_copy_excluded(self):
        self.assertEqual((self.audit['R02']['representative'], self.audit['R02']['action']),
                         ('R01', 'exclude_copy'))

    def test_real_repeat_retained(self):
        self.assertEqual([r['row_id'] for r in self.base if r['sample_id'] == 'S01'], ['R01', 'R03'])

    def test_conflict_and_copy_overlap(self):
        self.assertEqual([r['row_id'] for r in self.audit.values() if r['action'] == 'review_conflict'],
                         ['R11', 'R12', 'R18'])
        self.assertEqual(self.audit['R18']['copy_status'], 'copy')

    def test_conflict_not_resolved_by_input_order(self):
        head, *body = RAW.splitlines()
        other = records(render(b'\n'.join([head, *body[::-1]]) + b'\n')['audit.csv'])
        actions = {r['row_id']: r['action'] for r in other}
        self.assertEqual({actions[r] for r in ('R11', 'R12', 'R18')}, {'review_conflict'})

    def test_same_numeric_different_text_is_conflict(self):
        raw = HEAD + 'R1,S1,M,1,A,7.0\nR2,S1,M,1,A,7.00\n'
        self.assertEqual(len(records(render(raw.encode())['baseline.csv'])), 0)

    def test_status_tags_are_distinct(self):
        self.assertEqual([self.audit[k]['value_status'] for k in ('R09', 'R10', 'R19')],
                         ['outside_physical_domain', 'missing', 'invalid_token'])

    def test_fence_is_strict(self):
        self.assertEqual([outside(x, (2, 8)) for x in (1, 2, 8, 9)], [True, False, False, True])

    def test_iqr_known(self):
        self.assertEqual(fences([1, 2, 3, 4, 5]), ('evaluated', (-1.0, 7.0)))

    def test_small_group_and_zero_iqr(self):
        self.assertEqual(fences([1, 2, 3]), ('small_group', None))
        self.assertEqual(fences([7, 7, 7, 7, 12]), ('zero_iqr', None))

    def test_flag_is_not_deleted(self):
        self.assertEqual(self.audit['R08']['action'], 'keep_flagged_for_review')
        self.assertEqual([r['row_id'] for r in self.base if r['screen'] == 'flagged'], ['R08'])

    def test_comparison_independent_expected(self):
        a, b, c = (self.comparison[k] for k in 'ABC')
        cols = ('raw_valid_n', 'baseline_n', 'sensitivity_n', 'flagged_n', 'baseline_mean', 'sensitivity_mean')
        self.assertEqual(tuple(a[k] for k in cols), ('11', '7', '6', '1', '7.9286', '7.2500'))
        self.assertEqual(tuple(b[k] for k in cols), ('5', '5', '5', '0', '10.2000', '10.2000'))
        self.assertEqual((c['screen_status'], c['upper']), ('small_group', ''))

    def test_empty_file_with_header(self):
        result = render(HEAD.encode())
        self.assertEqual(records(result['audit.csv']), [])
        self.assertEqual(json.loads(result['lineage.json'])['raw_rows'], 0)

    def test_all_unusable_group(self):
        result = render((HEAD + 'R1,S1,M,1,A,\n').encode())
        row = records(result['comparison.csv'])[0]
        self.assertEqual((row['baseline_n'], row['baseline_mean']), ('0', ''))

    def test_lineage_counts_and_hash(self):
        info = json.loads(self.outputs['lineage.json'])
        self.assertEqual(info['input_sha256'], sha256(RAW).hexdigest())
        keys = 'raw_rows event_keys copy_rows conflict_rows conflict_events baseline_rows flagged_rows'.split()
        self.assertEqual([info[key] for key in keys], [20, 17, 2, 3, 1, 13, 1])
        self.assertFalse(info['modified_raw_values'])

    def test_reference_files(self):
        self.assertEqual(set(self.outputs), {p.name for p in (ROOT / 'outputs').iterdir()})
        for name, text in self.outputs.items():
            self.assertTrue(text.isascii())
            self.assertEqual((ROOT / 'outputs' / name).read_bytes(), text.encode('ascii'))

    def test_cli_creates_new_output_and_refuses_overwrite(self):
        with TemporaryDirectory() as d:
            dest = Path(d) / 'new'
            cmd = [sys.executable, '-m', 'repeat_qc', str(INPUT), '--out-dir', str(dest)]
            success = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(success.returncode, 0, success.stderr)
            self.assertEqual(success.stdout, self.outputs['report.txt'])
            self.assertEqual({p.name: p.read_bytes() for p in dest.iterdir()},
                             {k: v.encode('ascii') for k, v in self.outputs.items()})
            refusal = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(refusal.returncode, 2)
            self.assertEqual(INPUT.read_bytes(), RAW)

    def test_cli_malformed_input_keeps_destination_absent(self):
        with TemporaryDirectory() as d:
            bad, dest = Path(d) / 'bad.csv', Path(d) / 'new'
            bad.write_text(HEAD + 'R1,S1,M,1,A,"7', encoding='ascii')
            cmd = [sys.executable, '-m', 'repeat_qc', str(bad), '--out-dir', str(dest)]
            result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn('Error:', result.stderr)
            self.assertFalse(dest.exists())
