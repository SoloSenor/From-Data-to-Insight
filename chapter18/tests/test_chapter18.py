"""Chapter 18 unit, integration, and independent teaching-example checks."""
from contextlib import redirect_stderr, redirect_stdout
import csv
from decimal import Decimal, localcontext
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from clean_qc.core import (EVENTS, MASS_FACTORS, MOISTURE_FACTORS, SCHEMA, Value,
                           clean, measurement, profile, publish, render, shift_value)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/lab_batches.csv'
RAW = DATA.read_bytes()
HEADER = (','.join(SCHEMA) + '\n').encode('ascii')
VALID = b'B01,A,1000,g,8,pct\n'
REF = ROOT / 'outputs'
CATALOG = json.loads((ROOT / 'examples/catalog.json').read_text(encoding='utf-8'))


def mass(token, unit):
    return measurement(token, unit, MASS_FACTORS, 'g')


def moisture(token, unit):
    return measurement(token, unit, MOISTURE_FACTORS, 'pct', Decimal('100'))


def cli(*args):
    optimize = ['-O'] if sys.flags.optimize else []
    return subprocess.run([sys.executable, *optimize, '-m', *map(str, args)], cwd=ROOT,
                          capture_output=True, text=True, timeout=60)


class MeasurementTests(unittest.TestCase):
    def test_zero_is_observed(self):
        self.assertEqual(mass('0', 'g'), Value('0', 'observed', 'unchanged'))
        self.assertEqual(moisture('0', 'pct'), Value('0', 'observed', 'unchanged'))

    def test_negative_zero_normalized(self):
        self.assertEqual(mass('-0.0', 'g'), Value('0', 'observed', 'canonical_format'))

    def test_blanks_and_dash(self):
        for token in ('', ' ', '-', '\t- '):
            with self.subTest(token=token):
                self.assertEqual(mass(token, ''), Value('', 'missing', 'source_token'))

    def test_unknown_preserved(self):
        self.assertEqual(moisture(' UNKNOWN ', 'odd'), Value('', 'unknown', 'source_token'))

    def test_inapplicable_preserved(self):
        self.assertEqual(moisture('N/A', ''), Value('', 'not_applicable', 'source_token'))

    def test_unit_whitelist(self):
        for unit in ('', 'oz', 'milligram'):
            self.assertEqual(mass('1', unit).reason, 'unrecognized_unit')

    def test_invalid_numeric_tokens(self):
        for token in ('1,015', '1e3', 'NaN', 'inf', '+1', '.3', '1.', '1_000', 'ND', '\u0661'):
            with self.subTest(token=token):
                self.assertEqual(mass(token, 'g').reason, 'unrecognized_number_format')

    def test_length_of_numeric_token(self):
        self.assertEqual(mass('1234567890123', 'g').state, 'invalid')
        self.assertEqual(mass('0.1234567891', 'g').state, 'invalid')
        self.assertEqual(mass('123456789012', 'g').state, 'observed')

    def test_unit_conversions(self):
        for token, unit in (('1015', 'g'), ('1.015', ' kg '), ('1015000', 'MG')):
            self.assertEqual(mass(token, unit).text, '1015')
        self.assertEqual(mass('0.000000001', 'mg').text, '0.000000000001')

    def test_no_heuristic_unit_guess(self):
        self.assertEqual(moisture('0.084', 'pct').text, '0.084')
        self.assertEqual(moisture('0.084', 'fraction').text, '8.4')
        self.assertEqual(moisture('0.084', 'pp').text, '')

    def test_boundaries_after_conversion(self):
        for token, unit in (('100', 'pct'), ('1', 'fraction'), ('0', 'fraction')):
            self.assertEqual(moisture(token, unit).state, 'observed')
        for token, unit in (('-1', 'pct'), ('1.001', 'fraction'), ('100.001', 'pct')):
            self.assertEqual(moisture(token, unit).reason, 'outside_range')
        self.assertEqual(mass('-1', 'g').reason, 'outside_range')

    def test_format_change_documented(self):
        self.assertEqual(mass('1000.00 ', ' G '), Value('1000', 'observed', 'canonical_format'))

    def test_ordinary_decimal_precision_not_inherited(self):
        with localcontext() as ctx:
            ctx.prec = 2
            self.assertEqual(mass('1.015', 'kg').text, '1015')

    def test_shift_aliases(self):
        self.assertEqual(shift_value(' Day '), Value('A', 'observed', 'approved_alias'))
        self.assertEqual(shift_value('NIGHT'), Value('B', 'observed', 'approved_alias'))
        self.assertEqual(shift_value('A'), Value('A', 'observed', 'unchanged'))

    def test_unknown_shift_not_guessed(self):
        self.assertEqual(shift_value('swing'), Value('', 'invalid', 'unrecognized_shift'))
        self.assertEqual(shift_value(''), Value('', 'missing', 'source_token'))
        self.assertEqual(shift_value('unknown'), Value('', 'unknown', 'source_token'))
        self.assertEqual(shift_value('N/A').state, 'invalid')


class StructureTests(unittest.TestCase):
    def test_utf8_bom_accepted(self):
        self.assertEqual(clean(b'\xef\xbb\xbf' + HEADER + VALID), clean(HEADER + VALID))

    def test_empty_and_wrong_header_rejected(self):
        for raw in (b'', b'id,value\n', HEADER.replace(b'batch_id', b'shift_raw')):
            with self.assertRaisesRegex(ValueError, 'header'):
                clean(raw)

    def test_bad_encoding_rejected(self):
        with self.assertRaises(UnicodeDecodeError):
            clean(HEADER + b'\xff')

    def test_width_rejected(self):
        for raw in (b'B01,A,1,g,2\n', VALID.rstrip() + b',x\n', b'\n'):
            with self.assertRaisesRegex(ValueError, 'field count'):
                clean(HEADER + raw)

    def test_invalid_quoting_rejected(self):
        with self.assertRaises(csv.Error):
            clean(HEADER + b'B01,A,"abc,g,9,pct\n')

    def test_keys_are_not_repaired(self):
        for key in (b' B01', b'b01', b'B1', b''):
            with self.assertRaisesRegex(ValueError, 'batch ID'):
                clean(HEADER + VALID.replace(b'B01', key))

    def test_duplicate_key_fails(self):
        with self.assertRaisesRegex(ValueError, 'record 2'):
            clean(HEADER + VALID + VALID)

    def test_header_only_has_undefined_mean_and_coverage(self):
        rows, events = clean(HEADER)
        self.assertEqual((rows, events), ([], []))
        self.assertEqual(profile(rows)[0], ('ALL', 0, 0, 0, 0, 0, 0, 0, '', ''))

    def test_quoted_raw_and_embedded_cr_retained_in_ledger(self):
        raw = HEADER + b'B01,A,"1\r,015",g,8,pct\n'
        _, out = render(raw)
        rows = list(csv.DictReader(StringIO(out['changes.csv'], newline='')))
        self.assertEqual(tuple(rows[0]), EVENTS)
        self.assertEqual(rows[0]['source_value'], '1\r,015')


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.rows, self.events = clean(RAW)
        self.by_key = {row['batch_id']: row for row in self.rows}

    def test_every_row_retained_in_order(self):
        self.assertEqual(list(self.by_key), [f'B{i:02}' for i in range(1, 15)])

    def test_reference_conversions(self):
        self.assertEqual(self.by_key['B02']['mass_g'], '1015')
        self.assertEqual(self.by_key['B05']['mass_g'], '1015')
        self.assertEqual(self.by_key['B06']['moisture_pct'], '9.3')
        self.assertEqual(self.by_key['B13']['moisture_pct'], '8.4')

    def test_no_fill_for_nonobserved(self):
        for row in self.rows:
            for dest, state in [('mass_g', 'mass_state'), ('moisture_pct', 'moisture_state')]:
                self.assertEqual(row[dest] == '', row[state] != 'observed')

    def test_distinct_semantic_states(self):
        expected = {'B03': 'missing', 'B04': 'unknown', 'B07': 'not_applicable',
                    'B08': 'invalid', 'B09': 'observed', 'B10': 'invalid', 'B12': 'missing'}
        self.assertEqual({k: self.by_key[k]['moisture_state'] for k in expected}, expected)

    def test_zero_kept_in_file(self):
        self.assertEqual((self.by_key['B09']['mass_g'], self.by_key['B09']['moisture_pct']), ('0', '0'))

    def test_event_original_spelling_and_unit(self):
        self.assertIn(('B06', 'mass_g', '1.006', 'KG', '1006', 'observed', 'unit_conversion'), self.events)
        self.assertIn(('B02', 'shift', ' A ', '', 'A', 'observed', 'approved_alias'), self.events)
        self.assertIn(('B12', 'mass_g', '1,015', 'g', '', 'invalid', 'unrecognized_number_format'), self.events)

    def test_profile_total(self):
        self.assertEqual(profile(self.rows)[0], ('ALL', 14, 13, 8, 2, 1, 2, 1, '61.54', '7.55'))

    def test_profile_subgroups_and_unmapped(self):
        self.assertEqual(profile(self.rows)[1:], [
            ('A', 6, 6, 4, 1, 1, 0, 0, '66.67', '6.13'),
            ('B', 7, 6, 3, 1, 0, 2, 1, '50.00', '9.13'),
            ('UNMAPPED', 1, 1, 1, 0, 0, 0, 0, '100.00', '8.50')])

    def test_all_inapplicable_has_no_denominator(self):
        rows = [self.by_key['B07']]
        self.assertEqual(profile(rows)[0], ('ALL', 1, 0, 0, 0, 0, 0, 1, '', ''))

    def test_applicable_but_none_observed_has_zero_coverage(self):
        self.assertEqual(profile([self.by_key['B03']])[0], ('ALL', 1, 1, 0, 1, 0, 0, 0, '0.00', ''))

    def test_lineage_hashes_exact_input_and_no_fill(self):
        _, artifacts = render(RAW)
        trace = json.loads(artifacts['lineage.json'])
        self.assertEqual(trace, {'imputed': False, 'input_bytes': len(RAW),
                                 'input_sha256': sha256(RAW).hexdigest(), 'policy': 'lab-clean-v1',
                                 'retained_rows': 14})

    def test_reference_reports_byte_identical(self):
        _, artifacts = render(RAW)
        self.assertEqual(set(artifacts), {p.name for p in REF.iterdir()})
        for name, text in artifacts.items():
            self.assertEqual(text.encode('utf-8'), (REF / name).read_bytes(), name)

    def test_cli_end_to_end_and_raw_unchanged(self):
        with TemporaryDirectory() as temp:
            out = Path(temp) / 'out'
            run = cli('clean_qc', DATA, '--out-dir', out)
            self.assertEqual((run.returncode, run.stderr), (0, ''))
            self.assertEqual(run.stdout, (REF / 'report.txt').read_text())
            for path in REF.iterdir():
                self.assertEqual((out / path.name).read_bytes(), path.read_bytes())
            self.assertEqual(DATA.read_bytes(), RAW)

    def test_does_not_overwrite(self):
        with TemporaryDirectory() as temp:
            p = Path(temp) / 'report.txt'
            p.write_text('keep')
            with self.assertRaises(FileExistsError):
                publish(DATA, Path(temp))
            self.assertEqual(p.read_text(), 'keep')

    def test_cli_structure_error_creates_no_destination(self):
        with TemporaryDirectory() as temp:
            bad = Path(temp) / 'bad.csv'
            bad.write_bytes(HEADER + VALID + VALID)
            out = Path(temp) / 'out'
            result = cli('clean_qc', bad, '--out-dir', out)
            self.assertEqual(result.returncode, 2)
            self.assertIn('repeated batch ID', result.stderr)
            self.assertFalse(out.exists())

    def test_catalog_shape_and_ids(self):
        self.assertEqual([len(CATALOG[k]) for k in ('examples', 'solutions', 'intentional')], [30, 12, 8])
        self.assertEqual([r['id'] for r in CATALOG['examples']], [f'{n:02}' for n in range(1, 31)])
        self.assertEqual(sum(bool(r['exception']) for r in CATALOG['intentional']), 3)
        self.assertEqual(sum('correct_stdout' in r for r in CATALOG['intentional']), 5)

    def test_python_source_and_reference_stdout_ascii(self):
        for path in ROOT.rglob('*.py'):
            self.assertTrue(path.read_bytes().isascii(), path)
        for items in CATALOG.values():
            for item in items:
                self.assertTrue(item['stdout'].isascii(), item['file'])


class TeachingExamples(unittest.TestCase):
    pass


def teaching_test(item):
    def test(self):
        stdout, stderr = StringIO(), StringIO()
        if item['exception']:
            with self.assertRaises(Exception) as raised, redirect_stdout(stdout), redirect_stderr(stderr):
                runpy.run_path(str(ROOT / item['file']), run_name='__main__')
            self.assertEqual(type(raised.exception).__name__, item['exception'])
            self.assertTrue(str(raised.exception).isascii())
        else:
            with redirect_stdout(stdout), redirect_stderr(stderr):
                runpy.run_path(str(ROOT / item['file']), run_name='__main__')
        self.assertEqual(stdout.getvalue(), item['stdout'])
        self.assertEqual(stderr.getvalue(), '')
        if 'correct_stdout' in item:
            self.assertNotEqual(stdout.getvalue(), item['correct_stdout'])
    return test


for group in CATALOG.values():
    for item in group:
        setattr(TeachingExamples, 'test_example_' + item['id'], teaching_test(item))
