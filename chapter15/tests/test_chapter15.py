"""Verify executable artifacts and test the project against known input cases."""
import contextlib
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import pandas as pd

from by_shift.metrics import make_report, mark_batches, render_report
from by_shift.source import read_batches


ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / 'data/batches.csv'
CATALOG = json.loads((ROOT / 'examples/catalog.json').read_text())
HEADER = 'batch,shift,checked,passed\n'


class ExampleTests(unittest.TestCase):
    pass


def example_case(item):
    def exercise(self):
        path = ROOT / item['file']
        code = path.read_text()
        self.assertTrue(code.isascii())
        self.assertTrue(item['stdout'].isascii())
        stdout, stderr = io.StringIO(), io.StringIO()
        seen = None
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            try:
                exec(compile(code, str(path), 'exec'), {'__name__': '__main__'})
            except Exception as exc:
                seen = type(exc).__name__
        self.assertEqual(seen, item['exception'])
        self.assertEqual(stdout.getvalue(), item['stdout'])
        self.assertEqual(stderr.getvalue(), '')
    return exercise


for category, entries in CATALOG.items():
    for item in entries:
        setattr(ExampleTests, f'test_{category}_{item["id"]}', example_case(item))


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.data = read_batches(CSV)
        self.report = make_report(self.data)

    def from_text(self, text):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'batches.csv'
            path.write_text(text, encoding='utf-8')
            return read_batches(path)

    def test_data_types(self):
        self.assertEqual(self.data.dtypes.astype(str).to_dict(), {
            'batch': 'string', 'shift': 'string',
            'checked': 'Int64', 'passed': 'Int64',
        })

    def test_shift_order(self):
        self.assertEqual(self.report.index.tolist(), ['A', 'B', 'C', 'UNKNOWN', 'ALL'])

    def test_report_reference(self):
        self.assertEqual(render_report(self.report) + '\n',
                         (ROOT / 'outputs/report.txt').read_text())

    def test_report_reference_via_cli(self):
        run = subprocess.run([sys.executable, '-m', 'by_shift'], cwd=ROOT,
                             text=True, capture_output=True, check=True)
        self.assertEqual(run.stdout, (ROOT / 'outputs/report.txt').read_text())
        self.assertEqual(run.stderr, '')

    def test_cli_invalid_cutoff(self):
        run = subprocess.run([sys.executable, '-m', 'by_shift', '--min-checked', '0'],
                             cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn('positive integer', run.stderr)
        self.assertEqual(run.stdout, '')

    def test_pooled_totals_against_raw_csv(self):
        with CSV.open(newline='', encoding='utf-8') as src:
            rows = list(csv.DictReader(src))
        valid = [row for row in rows if row['checked']]
        count = sum(int(row['checked']) for row in valid)
        passed = sum(int(row['passed']) for row in valid)
        all_row = self.report.loc['ALL']
        self.assertEqual((all_row['rows'], all_row['recorded'], count, passed),
                         (len(rows), len(valid), 260, 221))
        self.assertEqual((all_row['checked'], all_row['passed']), (count, passed))
        self.assertAlmostEqual(all_row['item_rate'], passed / count)

    def test_recombine_partition(self):
        parts = self.report.drop(index='ALL')
        for column in ('rows', 'recorded', 'eligible', 'checked', 'passed'):
            with self.subTest(column=column):
                self.assertEqual(parts[column].sum(), self.report.loc['ALL', column])

    def test_recombine_batch_means(self):
        parts = self.report.drop(index='ALL')
        total = parts['batch_mean'].mul(parts['eligible']).sum(min_count=1)
        self.assertAlmostEqual(total / 6, self.report.loc['ALL', 'batch_mean'])
        self.assertAlmostEqual(self.report.loc['ALL', 'batch_mean'], .875)

    def test_rank_depends_on_unit(self):
        a, b = self.report.loc['A'], self.report.loc['B']
        self.assertLess(a['item_rate'], b['item_rate'])
        self.assertGreater(a['batch_mean'], b['batch_mean'])
        self.assertAlmostEqual(a['item_rate'], .82)
        self.assertAlmostEqual(a['batch_mean'], .90)
        self.assertAlmostEqual(b['item_rate'], 122 / 140)
        self.assertAlmostEqual(b['batch_mean'], (0.9 + 0.9 + 0.8) / 3)

    def test_zero_and_missing_batch_rate_vs_zero_pass(self):
        frame = self.from_text(HEADER + 'P01,A,0,0\nP02,A,,\nP03,A,7,0\n')
        rows = mark_batches(frame)
        self.assertTrue(rows.loc[:1, 'rate'].isna().all())
        self.assertEqual(rows.at[2, 'rate'], 0)
        self.assertEqual(make_report(frame).at['A', 'item_rate'], 0)

    def test_two_distinct_no_rate_flags(self):
        data = self.from_text(HEADER + 'P01,A,0,0\nP02,C,,\n')
        report = make_report(data)
        self.assertEqual(report.at['A', 'flag'], 'NO_CHECK')
        self.assertEqual(report.at['C', 'flag'], 'NO_DATA')
        self.assertEqual(report.at['A', 'checked'], 0)
        self.assertTrue(pd.isna(report.at['C', 'checked']))
        self.assertTrue(report['item_rate'].isna().all())
        self.assertTrue(report['batch_mean'].isna().all())

    def test_empty_input(self):
        report = make_report(self.from_text(HEADER))
        self.assertEqual(report.index.tolist(), ['ALL'])
        self.assertEqual(report.loc['ALL', ['rows', 'recorded', 'eligible']].tolist(), [0, 0, 0])
        self.assertEqual(report.at['ALL', 'flag'], 'NO_DATA')
        self.assertTrue(pd.isna(report.at['ALL', 'item_rate']))

    def test_unknown_only(self):
        data = self.from_text(HEADER + 'P01,,3,1\n')
        report = make_report(data)
        self.assertEqual(report.index.tolist(), ['UNKNOWN', 'ALL'])
        self.assertAlmostEqual(report.at['UNKNOWN', 'item_rate'], 1 / 3)
        self.assertAlmostEqual(report.at['ALL', 'item_rate'], 1 / 3)

    def test_transform_alignment_and_no_mutation(self):
        data = self.data.iloc[::-1].set_axis(range(61, 71))
        marked = mark_batches(data)
        self.assertTrue(marked.index.equals(data.index))
        self.assertNotIn('rate', data.columns)
        self.assertEqual(marked['batch'].tolist(), data['batch'].tolist())
        self.assertAlmostEqual(marked.set_index('batch').at['P01', 'gap'], .18)
        self.assertAlmostEqual(marked.set_index('batch').at['P10', 'gap'], 0)

    def test_cutoff_is_inclusive_and_only_changes_flags(self):
        other = make_report(self.data, min_checked=100)
        self.assertEqual(self.report.at['A', 'flag'], 'LOW_N')
        self.assertEqual(other.at['A', 'flag'], 'OK')
        pd.testing.assert_frame_equal(other.drop(columns='flag'),
                                      self.report.drop(columns='flag'))

    def test_invalid_cutoffs(self):
        for cutoff in (True, 0, -1, 4.0):
            with self.subTest(cutoff=cutoff), self.assertRaises(ValueError):
                make_report(self.data, min_checked=cutoff)

    def test_contract_rejects_invalid_rows(self):
        cases = {
            'header': ('wrong\n', 'header'),
            'width': (HEADER + 'P01,A,1\n', 'column count'),
            'wide': (HEADER + 'P01,A,1,1,1\n', 'column count'),
            'pair': (HEADER + 'P01,A,1,\n', 'pair'),
            'pair_inverse': (HEADER + 'P01,A,,1\n', 'pair'),
            'negative': (HEADER + 'P01,A,-1,0\n', 'count'),
            'non_integer': (HEADER + 'P01,A,1.5,0\n', 'count'),
            'too_large': (HEADER + 'P01,A,1000000001,0\n', 'count'),
            'inconsistent': (HEADER + 'P01,A,1,2\n', 'exceeds'),
            'duplicate': (HEADER + 'P01,A,1,1\nP01,B,2,2\n', 'duplicate'),
            'batch': (HEADER + 'P, A,1,1\n', 'invalid or duplicate batch'),
            'shift': (HEADER + 'P01,D,1,1\n', 'shift code'),
            'csv': (HEADER + '"P01,A,1,1\n', 'Malformed CSV'),
        }
        for name, (content, message) in cases.items():
            with self.subTest(case=name), self.assertRaisesRegex(ValueError, message):
                self.from_text(content)

    def test_valid_maximum_count(self):
        frame = self.from_text(HEADER + 'P01,A,1000000000,1000000000\n')
        self.assertEqual(make_report(frame).at['ALL', 'checked'], 10**9)


if __name__ == '__main__':
    unittest.main()
