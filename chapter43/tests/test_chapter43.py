import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from regression_lab.core import audit, gradient, load, metrics, models, study

PATH = Path('data/batches.csv')


class RegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report, cls.rows = study(PATH)

    def test_gradient_finite_difference(self):
        x, y, w, b = [[1, 3], [2, 4], [7, 6]], [4, -2, 1], np.array([0.4, 0.8]), -0.7
        _, dw, db = gradient(x, y, w, b)
        h = 1e-5
        for i in range(2):
            v = np.eye(2)[i] * h
            approx = (gradient(x, y, w + v, b)[0] - gradient(x, y, w - v, b)[0]) / (2*h)
            self.assertAlmostEqual(dw[i], approx, places=7)
        self.assertAlmostEqual(db, (gradient(x, y, w, b+h)[0] - gradient(x, y, w, b-h)[0])/(2*h), places=7)

    def test_gradient_descent(self):
        old, dw, db = gradient([[1], [2]], [2, 4], [0], 0)
        self.assertLess(gradient([[1], [2]], [2, 4], -0.1*dw, -0.1*db)[0], old)
        self.assertGreater(gradient([[1], [2]], [2, 4], -2*dw, -2*db)[0], old)

    def test_shapes(self):
        with self.assertRaises(ValueError):
            metrics([[1], [2]], [1, 2])
        with self.assertRaises(ValueError):
            gradient([[1], [2]], [1], [0], 0)

    def test_undefined_r2(self):
        for y in ([], [3], [3, 3]):
            with self.subTest(y=y):
                self.assertIsNone(metrics(y, y)['r2'])
        self.assertIsNone(metrics([], [])['mae'])

    def test_metrics(self):
        m = metrics([4, 6], [4, 10])
        self.assertEqual(m['mae'], 2)
        self.assertAlmostEqual(m['rmse'], np.sqrt(8))
        self.assertEqual(m['r2'], -7)
        self.assertEqual(m['bias'], 2)
        self.assertEqual(metrics([4, 6], [6, 4])['bias'], 0)

    def test_audit_inclusive(self):
        m = audit(np.array(['A', 'A', 'B']), np.array([1, 2, 3]),
                  np.array([1, 2, 3]), np.array([1, 2, 3]), 1, 2)
        self.assertEqual(m['inside']['n'], 2)
        self.assertEqual(m['outside']['n'], 1)

    def test_holdout_outcomes_and_inputs_do_not_change_selection(self):
        with TemporaryDirectory() as d:
            p = Path(d)/'altered.csv'
            with PATH.open() as src:
                records = list(csv.reader(src))
            for row in records[79:]:
                row[-1] = '900'
                row[2] = '40'
            with p.open('w', newline='') as out:
                csv.writer(out).writerows(records)
            updated, _ = study(p)
        for key in ('selected', 'validation', 'standardized_coefficients', 'moisture_bounds'):
            self.assertEqual(updated[key], self.report[key])
        self.assertNotEqual(updated['test'], self.report['test'])

    def test_validation_selects_by_mae(self):
        score = self.report['validation']
        self.assertEqual(self.report['selected'], min(('ols', 'ridge', 'lasso'), key=lambda k: score[k]['mae']))
        self.assertEqual(self.report['selected'], 'ridge')

    def test_reference_and_baseline(self):
        _, _, _, y = load(PATH)
        self.assertTrue(all(r[-1] == np.median(y[:78]) for r in self.rows))
        self.assertEqual([r[0] for r in self.rows], list(range(79, 109)))
        self.assertAlmostEqual(self.report['test']['all']['mae'], 5.651, places=3)
        self.assertAlmostEqual(self.report['baseline_test']['all']['mae'], 4.525, places=3)

    def test_domain(self):
        _, _, x, _ = load(PATH)
        self.assertEqual(self.report['moisture_bounds'], [min(x[:78, 0]), max(x[:78, 0])])
        self.assertEqual(self.report['test']['inside']['n'], 16)
        self.assertEqual(self.report['test']['outside']['n'], 14)
        self.assertTrue(all(row[6] > 0 for row in self.rows if row[3] == 'outside'))
        self.assertEqual(self.report['test']['outside']['bias'], self.report['test']['outside']['mae'])

    def test_scaler_and_regularization(self):
        _, _, x, y = load(PATH)
        m = models()
        for k in ('ols', 'ridge', 'lasso'):
            m[k].fit(x[:60], y[:60])
            np.testing.assert_allclose(m[k][0].mean_, x[:60].mean(axis=0))
        self.assertLess(np.linalg.norm(m['ridge'][-1].coef_), np.linalg.norm(m['ols'][-1].coef_))

    def test_bad_input(self):
        variants = [PATH.read_text().replace('moisture', 'invalid', 1),
                    PATH.read_text().replace('\n1,A,', '\n2,A,', 1),
                    PATH.read_text().replace('\n1,A,', '\n1,C,', 1),
                    PATH.read_text().replace(PATH.read_text().splitlines()[1].split(',')[2], 'nan', 1)]
        with TemporaryDirectory() as d:
            path = Path(d)/'bad.csv'
            for text in variants:
                with self.subTest(text=text.splitlines()[1]):
                    path.write_text(text)
                    with self.assertRaises(ValueError):
                        load(path)
