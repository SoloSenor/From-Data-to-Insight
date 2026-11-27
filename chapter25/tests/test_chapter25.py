import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import pandas as pd
from mix_audit.core import (build, compare, decompose, measured_weights,
                            parse_data, read_data, reversal, summarize, weighted_mean)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
KEYS = ['period', 'shift']
RAW = (DATA / 'pellets.csv').read_bytes()


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.x = read_data(DATA / 'pellets.csv')
        self.cells = summarize(self.x, KEYS)

    def test_ids_survive(self):
        self.assertEqual(self.x['batch_id'].tolist(), [f'{i:03d}' for i in range(1, 17)])

    def test_input_errors(self):
        for raw in (b'', RAW.replace(b'002,', b'001,'), RAW.replace(b',320', b',NaN'),
                    RAW.replace(b',320', b',inf'), RAW.replace(b',320', b',-1'),
                    RAW.replace(b',day,', b',other,'), RAW.replace(b'batch_id', b'id')):
            with self.subTest(raw=raw[:20]), self.assertRaises(ValueError):
                parse_data(raw)

    def test_counts(self):
        self.assertEqual(self.cells['rows'].tolist(), [6, 2, 2, 6])
        self.assertEqual(self.cells['measured'].tolist(), [6, 2, 2, 5])
        self.assertAlmostEqual(self.cells.iloc[-1]['coverage'], 5/6)

    def test_zero_is_measured(self):
        x = parse_data(RAW.replace(b'9.8,\n', b'9.8,0\n'))
        self.assertEqual(x['strength_n'].count(), 16)
        self.assertEqual(x.iloc[-1]['strength_n'], 0)

    def test_subgroup_means(self):
        self.assertEqual(self.cells['mean_n'].tolist(), [345, 285, 355, 295])

    def test_measured_mix(self):
        self.assertEqual(measured_weights(self.cells, 'baseline'), {'day': .75, 'night': .25})
        self.assertEqual(measured_weights(self.cells, 'current'), {'day': 2/7, 'night': 5/7})

    def test_observed_and_standardized(self):
        rows, _ = compare(self.cells)
        self.assertEqual([r['method'] for r in rows],
                         ['observed', 'baseline_measured', 'equal_shift', 'current_measured'])
        self.assertEqual(rows[0]['baseline_n'], 330)
        self.assertAlmostEqual(rows[0]['current_n'], 2185/7)
        self.assertEqual(rows[1]['current_n'], 340)
        self.assertEqual(rows[2]['baseline_n'], 315)
        for r in rows[1:]:
            self.assertAlmostEqual(r['change_n'], 10)

    def test_decomposition(self):
        r = decompose(self.cells)
        self.assertEqual(r['within_shift_n'], 10)
        self.assertAlmostEqual(r['composition_at_current_means_n'], -195/7)
        self.assertAlmostEqual(r['observed_change_n'], -125/7)
        self.assertAlmostEqual(r['within_shift_n'] + r['composition_at_current_means_n'],
                               r['observed_change_n'])

    def test_reversal_and_tie(self):
        self.assertIs(reversal(self.cells), True)
        cells = self.cells.copy()
        cells.loc[3, 'mean_n'] = 285
        self.assertIs(reversal(cells), False)

    def test_bad_weights(self):
        bad = ({'day': 1}, {'day': .5, 'night': .7}, {'day': -1, 'night': 2},
               {'day': True, 'night': 0}, {'day': float('nan'), 'night': 0},
               {'day': float('inf'), 'night': 0}, {'day': '0.5', 'night': .5})
        for weights in bad:
            with self.subTest(weights=weights), self.assertRaises(ValueError):
                weighted_mean(self.cells, 'current', weights)

    def test_empty_cell_and_support(self):
        x = self.x.query("period != 'current' or shift != 'day'")
        cells = summarize(x, KEYS)
        self.assertEqual(cells.at[2, 'rows'], 0)
        self.assertTrue(pd.isna(cells.at[2, 'coverage']))
        self.assertIsNone(reversal(cells))
        with self.assertRaisesRegex(ValueError, 'current/day'):
            weighted_mean(cells, 'current', {'day': .5, 'night': .5})
        self.assertEqual(weighted_mean(cells, 'current', {'day': 0, 'night': 1}), 295)

    def test_unmeasured_cell_distinct_from_empty(self):
        cells = summarize(self.x.tail(1), KEYS)
        self.assertEqual(cells.at[3, 'rows'], 1)
        self.assertEqual(cells.at[3, 'coverage'], 0)
        self.assertTrue(pd.isna(cells.at[3, 'mean_n']))
        with self.assertRaisesRegex(ValueError, 'no measured'):
            measured_weights(cells, 'current')

    def test_weight_sensitivity(self):
        cells = self.cells.copy()
        cells.loc[2, 'mean_n'] = 365
        cells.loc[3, 'mean_n'] = 265
        rows = compare(cells)[0]
        self.assertAlmostEqual(rows[1]['change_n'], 10)
        self.assertAlmostEqual(rows[2]['change_n'], 0)
        self.assertLess(rows[3]['change_n'], 0)

    def test_project_outputs(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / 'results'
            report = build(DATA, out)
            self.assertEqual(report['input_sha256'], hashlib.sha256(RAW).hexdigest())
            ref = ROOT / 'outputs'
            self.assertEqual(sorted(p.name for p in out.iterdir()), sorted(p.name for p in ref.iterdir()))
            for path in ref.iterdir():
                self.assertEqual((out / path.name).read_bytes(), path.read_bytes(), path.name)
            with self.assertRaises(FileExistsError):
                build(DATA, out)
            self.assertEqual((DATA / 'pellets.csv').read_bytes(), RAW)

    def test_cli_rejects_missing_support_without_output(self):
        with TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            rows = [line for line in RAW.splitlines(keepends=True) if b',current,day,' not in line]
            (tmp / 'pellets.csv').write_bytes(b''.join(rows))
            out = tmp / 'results'
            cmd = [sys.executable, '-m', 'mix_audit', str(tmp), '--out-dir', str(out)]
            run = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=30)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(run.stdout, '')
            self.assertIn('current/day', run.stderr)
            self.assertFalse(out.exists())

    def test_cli_success(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / 'results'
            cmd = [sys.executable, '-m', 'mix_audit', 'data', '--out-dir', str(out)]
            run = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=30)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(json.loads(run.stdout), json.loads((out / 'quality.json').read_text()))


if __name__ == '__main__':
    unittest.main()
