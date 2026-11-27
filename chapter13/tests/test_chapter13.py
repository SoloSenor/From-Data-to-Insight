"""Validate examples, input contracts and report invariants."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import csv
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
import warnings

import numpy as np

from quality_report.reporting import DataError, analyze, load_readings, make_report, safe_ratio

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/readings.csv'
HEADER = 'batch_id,target_mm,probe_a_mm,probe_b_mm,probe_c_mm\n'


class ReportTests(unittest.TestCase):
    def file(self, content):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / 'input.csv'
        path.write_bytes(content.encode('utf-8') if isinstance(content, str) else content)
        return path

    def test_sample_matches_manual_reference(self):
        expected = (ROOT / 'tests/fixtures/expected-report.txt').read_text()
        self.assertEqual(make_report(DATA) + '\n', expected)
        self.assertEqual((ROOT / 'outputs/report.txt').read_text(), expected)

    def test_axis_counts_and_invariants(self):
        rows = list(csv.DictReader(StringIO(make_report(DATA))))
        for row in rows:
            count = {key: int(row[key]) for key in ['planned', 'observed', 'missing', 'pass', 'fail']}
            self.assertEqual(count['planned'], count['observed'] + count['missing'])
            self.assertEqual(count['observed'], count['pass'] + count['fail'])
        for field in ('planned', 'observed', 'missing', 'pass', 'fail'):
            for prefix in ('batch:', 'probe:'):
                self.assertEqual(int(rows[0][field]), sum(int(row[field]) for row in rows
                                                         if row['scope'].startswith(prefix)))

    def test_exact_boundary_and_missing(self):
        ids, target, raw = load_readings(DATA)
        valid, passing, error = analyze(target, raw)
        self.assertEqual(ids[3], 'B04')
        self.assertEqual(error[0].tolist(), [0.0, 2.0, 1.0])
        self.assertEqual(passing[0].tolist(), [True, True, True])
        self.assertEqual(passing[1].tolist(), [False, True, False])
        self.assertFalse(valid[3].any())
        self.assertTrue(np.isnan(error[3]).all())

    def test_independent_scalar_reference(self):
        targets = np.array([10, 20, 30, 40], dtype=float)
        raw = np.array([[10, 13, 7], [23, np.nan, 20], [np.nan] * 3, [38, 44, 42]])
        want_valid, want_passing = [], []
        for target, row in zip(targets.tolist(), raw.tolist()):
            seen, accepted = [], []
            for reading, bias in zip(row, (0, 1, -1)):
                present = reading == reading
                seen.append(present)
                accepted.append(present and abs((reading - bias) - target) <= 2)
            want_valid.append(seen)
            want_passing.append(accepted)
        seen, passing, _ = analyze(targets, raw)
        self.assertEqual(seen.tolist(), want_valid)
        self.assertEqual(passing.tolist(), want_passing)

    def test_empty_report(self):
        self.assertIn('ALL,0,0,0,0,0,NA', make_report(self.file(HEADER)))

    def test_all_missing(self):
        self.assertIn('ALL,3,0,3,0,0,NA', make_report(self.file(HEADER + 'a,12,,,\n')))

    def test_zero_reading_is_not_missing(self):
        self.assertIn('ALL,3,1,2,1,0,100.0%', make_report(self.file(HEADER + 'a,0,0,,\n')))

    def test_real_zero_percent(self):
        self.assertIn('ALL,3,1,2,0,1,0.0%', make_report(self.file(HEADER + 'a,10,0,,\n')))

    def test_accept_bom_and_whitespace_blank(self):
        self.assertIn('ALL,3,0,3,0,0,NA', make_report(self.file('\ufeff' + HEADER + 'a,12, ,,\n')))

    def test_invalid_headers(self):
        for content in ('', HEADER.replace('probe_a', 'probe_d'), 'batch_id,target_mm\n'):
            with self.subTest(content=content), self.assertRaisesRegex(DataError, 'invalid header'):
                load_readings(self.file(content))

    def test_bad_rows(self):
        invalid = ['a,12,,\n', 'a,12,,,,\n', '!,12,,,\n', 'a,,1,,\n', 'a,12,x,,\n',
                   'a,12,-1,,\n', 'a,12,inf,,\n', 'a,12,nan,,\n', 'a,nan,,,\n',
                   'a,12,1000001,,\n', 'a,12,,,\na,12,,,\n', 'a,"12,,,\n']
        for row in invalid:
            with self.subTest(row=row), self.assertRaises(DataError):
                load_readings(self.file(HEADER + row))

    def test_invalid_encoding(self):
        with self.assertRaisesRegex(DataError, 'encoding'):
            load_readings(self.file(HEADER.encode() + b'\xff'))

    def test_shape_dtype_and_range(self):
        cases = [(np.array([10.]), np.zeros((1, 1))),
                 (np.array([[10.]]), np.zeros((1, 3))),
                 (np.array([10]), np.zeros((1, 3))),
                 (np.array([np.nan]), np.zeros((1, 3))),
                 (np.array([10.]), np.array([[9., np.inf, 11.]]))]
        for target, raw in cases:
            with self.subTest(target=target, raw=raw), self.assertRaises(DataError):
                analyze(target, raw)

    def test_safe_ratio_no_invalid_calculations(self):
        with np.errstate(divide='raise', invalid='raise'):
            result = safe_ratio(np.array([0, 0, 1]), np.array([0, 2, 4]))
        np.testing.assert_equal(result, [np.nan, 0.0, 0.25])

    def test_cli_success(self):
        done = subprocess.run([sys.executable, '-m', 'quality_report'], cwd=ROOT,
                              capture_output=True, text=True)
        self.assertEqual((done.returncode, done.stderr), (0, ''))
        self.assertEqual(done.stdout, (ROOT / 'tests/fixtures/expected-report.txt').read_text())

    def test_cli_rejects_bad_or_unreadable_file(self):
        for code, path in [(1, ROOT / 'no-such.csv'), (2, self.file('incorrect\n'))]:
            done = subprocess.run([sys.executable, '-m', 'quality_report', str(path)], cwd=ROOT,
                                  capture_output=True, text=True)
            self.assertEqual(done.returncode, code)
            self.assertEqual(done.stdout, '')
            self.assertTrue(done.stderr.startswith('Error: '))
            self.assertTrue(done.stderr.isascii())


class ExampleTests(unittest.TestCase):
    pass


def make_test(item):
    def test(self):
        path = ROOT / item['file']
        self.assertTrue(path.read_text().isascii())
        output, errors = StringIO(), StringIO()
        caught = None
        with warnings.catch_warnings(), redirect_stdout(output), redirect_stderr(errors):
            warnings.simplefilter('error')
            try:
                runpy.run_path(str(path), run_name='__main__')
            except Exception as exc:
                caught = type(exc).__name__
                self.assertTrue(str(exc).isascii())
        self.assertEqual(caught, item['exception'])
        self.assertEqual(output.getvalue(), item['stdout'])
        self.assertTrue(output.getvalue().isascii())
        self.assertEqual(errors.getvalue(), '')
        if 'correct_stdout' in item:
            self.assertNotEqual(output.getvalue(), item['correct_stdout'])
    return test


catalog = json.loads((ROOT / 'examples/catalog.json').read_text())
for group, items in catalog.items():
    for item in items:
        setattr(ExampleTests, f"test_{group}_{item['id']}", make_test(item))
