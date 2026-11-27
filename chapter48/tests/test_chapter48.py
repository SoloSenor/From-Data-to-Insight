import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from report_lab.core import load, study, wilson

PATH = Path('data/inspection.csv')


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load(PATH)
        cls.r = study(cls.data)

    def test_counts(self):
        self.assertEqual(list(self.data.values()), [(100, 10), (300, 90), (300, 36), (100, 32)])

    def test_crude_rates(self):
        np.testing.assert_allclose(self.r['crude_rates'], [.25, .17])
        self.assertAlmostEqual(self.r['crude_change_pp'], -8)

    def test_fixed_rates(self):
        np.testing.assert_allclose(self.r['fixed_mix_rates'], [.25, .27])
        self.assertAlmostEqual(self.r['fixed_mix_change_pp'], 2)

    def test_standardized_weights_do_not_use_after(self):
        other = {**self.data, ('after', 'A'): (1000, 120)}
        result = study(other)
        self.assertEqual(result['baseline_weights'], [.25, .75])
        self.assertEqual(result['fixed_mix_rates'], self.r['fixed_mix_rates'])
        self.assertNotEqual(result['crude_rates'], self.r['crude_rates'])

    def test_composition_identity(self):
        self.assertAlmostEqual(self.r['composition_pp'], -10)
        self.assertAlmostEqual(self.r['composition_pp'] + self.r['fixed_mix_change_pp'],
                               self.r['crude_change_pp'])

    def test_strata_each_increase(self):
        rates = [d['rate'] for d in self.r['cells']]
        np.testing.assert_allclose(np.array(rates[2:])-rates[:2], [.02, .02])

    def test_wilson_bounds_for_zero_and_all(self):
        a, b = wilson(100, 0), wilson(100, 100)
        self.assertAlmostEqual(a[0], 0)
        self.assertAlmostEqual(b[1], 1)
        self.assertGreater(a[1], 0)
        self.assertAlmostEqual(a[1], 1-b[0])

    def test_wilson_guards_counts(self):
        for n, x in ((0, 0), (1, 2), (2, -1)):
            with self.assertRaises(ValueError):
                wilson(n, x)

    def test_interval_reproducible_and_spans_zero(self):
        interval = self.r['fixed_change_interval_pp']
        self.assertEqual(interval, study(self.data)['fixed_change_interval_pp'])
        self.assertEqual([round(i, 1) for i in interval], [-5.9, 10.3])
        self.assertLess(interval[0], 0)
        self.assertGreater(interval[1], 0)

    def test_interval_rejects_tiny_simulation(self):
        with self.assertRaises(ValueError):
            study(self.data, repeats=20)

    def test_load_rejects_invalid_cells(self):
        with PATH.open(newline='') as file:
            rows = list(csv.reader(file))
        variants = [rows[:-1], rows+[rows[1]], rows[:1]+[['before', 'A', '0', '0']]+rows[2:],
                    rows[:1]+[['before', 'C', '100', '10']]+rows[2:],
                    rows[:1]+[['before', 'A', '10', '11']]+rows[2:]]
        with TemporaryDirectory() as temp:
            p = Path(temp)/'invalid.csv'
            for data in variants:
                with self.subTest(data=data):
                    with p.open('w', newline='') as f:
                        csv.writer(f).writerows(data)
                    with self.assertRaises(ValueError):
                        load(p)

    def test_cell_order_does_not_change_report(self):
        self.assertEqual(self.r, study(dict(reversed(list(self.data.items())))))

    def test_report_keeps_assumptions(self):
        self.assertEqual(self.r['design'], 'synthetic')
        info = self.r['uncertainty']
        self.assertIn('independent', info['method'])
        self.assertTrue(info['weights_and_counts_fixed'])
        self.assertEqual(info['level'], .95)
