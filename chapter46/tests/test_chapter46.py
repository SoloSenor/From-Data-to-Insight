import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from sklearn.metrics import average_precision_score, confusion_matrix
from audit_lab.core import (AUDIT, REFERENCE, THRESHOLD, counts, fit_model,
                            load, local_terms, permutation, study)

PATH = Path('data/batches.csv')


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x, cls.y, cls.g = load(PATH)
        cls.model = fit_model(cls.x, cls.y)
        cls.r, cls.rows = study(PATH)

    def test_days_and_threshold(self):
        self.assertEqual([row[0] for row in self.rows], list(range(721, 901)))
        self.assertEqual([row[-1] for row in self.rows],
                         [int(row[-2] >= THRESHOLD) for row in self.rows])

    def test_scaler_training_only(self):
        np.testing.assert_allclose(self.model[0].mean_, self.x[REFERENCE].mean(axis=0))
        self.assertEqual(self.model.n_features_in_, 4)

    def test_audit_mutations_do_not_change_model(self):
        x, y = self.x.copy(), self.y.copy()
        x[AUDIT], y[AUDIT] = 100, 1-y[AUDIT]
        other = fit_model(x, y)
        np.testing.assert_array_equal(self.model[0].mean_, other[0].mean_)
        np.testing.assert_array_equal(self.model[1].coef_, other[1].coef_)
        np.testing.assert_array_equal(self.model[1].intercept_, other[1].intercept_)

    def test_local_rebuilds_raw_and_probability(self):
        x = self.x[AUDIT]
        bias, terms = local_terms(self.model, x)
        raw = bias + terms.sum(axis=1)
        np.testing.assert_allclose(raw, self.model.decision_function(x))
        np.testing.assert_allclose(1/(1+np.exp(-raw)), self.model.predict_proba(x)[:, 1])
        np.testing.assert_array_equal(local_terms(self.model, self.model[0].mean_[None])[1], 0)

    def test_known_audit_outputs(self):
        r = self.r
        self.assertAlmostEqual(r['audit_ap'], 0.763, places=3)
        self.assertEqual([(v['fn'], v['positives']) for v in r['groups'].values()],
                         [(16, 38), (22, 43), (1, 2)])
        self.assertEqual(r['overall']['fn'], 39)
        self.assertAlmostEqual(r['permutation']['a_pair']['mean'], 0.245, places=3)

    def test_group_counts_add_to_total(self):
        r = self.r
        for k in ('n', 'tn', 'tp', 'fp', 'fn', 'positives'):
            self.assertEqual(r['overall'][k], sum(g[k] for g in r['groups'].values()))
        self.assertAlmostEqual(r['overall']['fnr'], 39/83)

    def test_confusion_matches_sklearn(self):
        y = [row[2] for row in self.rows]
        pred = [row[-1] for row in self.rows]
        ref = confusion_matrix(y, pred, labels=[0, 1]).ravel().tolist()
        self.assertEqual([counts(y, pred)[k] for k in ('tn', 'fp', 'fn', 'tp')], ref)

    def test_undefined_is_not_zero(self):
        self.assertIsNone(counts([], [])['error'])
        self.assertIsNone(counts([0, 0], [0, 1])['fnr'])
        self.assertIsNone(counts([1, 1], [0, 1])['fpr'])
        self.assertIsNone(counts([1, 1], [0, 0])['precision'])
        self.assertEqual(counts([1], [1])['fnr'], 0)

    def test_bad_binary_vectors(self):
        for y, p in (([1], [0, 1]), ([2], [0]), ([[1]], [[0]]), ([1], [np.nan])):
            with self.subTest(y=y, p=p), self.assertRaises(ValueError):
                counts(y, p)

    def test_joint_permutation_and_unchanged_inputs(self):
        x, y = self.x[AUDIT].copy(), self.y[AUDIT].copy()
        saved = x.copy()
        r = permutation(self.model, x, y, (0, 1), repeats=3)
        idx = np.random.default_rng(46).permutation(len(x))
        sample = np.column_stack((x[idx, :2], x[:, 2:]))
        ap = lambda z: average_precision_score(y, self.model.predict_proba(z)[:, 1])
        self.assertAlmostEqual(r['drops'][0], ap(x)-ap(sample))
        self.assertAlmostEqual(r['sd'], np.std(r['drops'], ddof=1))
        self.assertEqual(r, permutation(self.model, x, y, (0, 1), repeats=3))
        np.testing.assert_array_equal(x, saved)

    def test_invalid_permutations(self):
        x = self.x[AUDIT]
        for y, columns, repeats in ((np.zeros(len(x)), (0,), 3),
                                     (self.y[AUDIT], (), 3), (self.y[AUDIT], (0,), 1)):
            with self.assertRaises(ValueError):
                permutation(self.model, x, y, columns, repeats)

    def test_bad_fixture_data(self):
        with PATH.open(newline='') as file:
            rows = list(csv.reader(file))
        for col, value in ((0, '0'), (1, 'Z'), (2, 'inf'), (6, '2')):
            with self.subTest(column=col), TemporaryDirectory() as td:
                out = Path(td)/'bad.csv'
                test_rows = [r.copy() for r in rows]
                test_rows[1][col] = value
                with out.open('w', newline='') as file:
                    csv.writer(file).writerows(test_rows)
                with self.assertRaises(ValueError):
                    load(out)

    def test_row_ap_reconciles(self):
        y = [row[2] for row in self.rows]
        p = [row[3] for row in self.rows]
        self.assertAlmostEqual(average_precision_score(y, p), self.r['audit_ap'])
