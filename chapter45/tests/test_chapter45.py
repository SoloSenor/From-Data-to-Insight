import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from sklearn.metrics import average_precision_score, brier_score_loss
from ensemble_lab.core import TRAIN, VALID, TEST, choose, gini, load, models, scores, study

PATH = Path('data/batches.csv')


class EnsembleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report, cls.names, cls.rows = study(PATH)
        cls.x, cls.y = load(PATH)

    def changed(self, transform, run=study):
        with TemporaryDirectory() as td:
            path = Path(td) / 'changed.csv'
            with PATH.open(newline='') as h:
                rows = list(csv.reader(h))
            transform(rows)
            with path.open('w', newline='') as h:
                csv.writer(h).writerows(rows)
            return run(path)

    def test_gini_and_weighted_gain(self):
        self.assertEqual(gini([1, 1]), 0)
        self.assertEqual(gini([0, 1]), 0.5)
        self.assertAlmostEqual(0.5 - 0.75*gini([0, 0, 1, 1, 1, 1]), 1/6)

    def test_invalid_jini_labels(self):
        for v in ([], [[1, 0]], [1, 2], [0, np.nan]):
            with self.subTest(v=v), self.assertRaises(ValueError):
                gini(v)

    def test_slices_partition_days(self):
        days = np.arange(1, 901)
        self.assertEqual([days[s].size for s in (TRAIN, VALID, TEST)], [540, 180, 180])
        np.testing.assert_array_equal(np.concatenate([days[s] for s in (TRAIN, VALID, TEST)]), days)
        self.assertEqual([r[0] for r in self.rows], list(range(721, 901)))

    def test_invalid_csv_data(self):
        for column, value in ((0, '0'), (1, 'nan'), (4, '2')):
            with self.subTest(column=column), self.assertRaises(ValueError):
                self.changed(lambda rows: rows[1].__setitem__(column, value), load)

    def test_metrics_require_both_labels(self):
        with self.assertRaises(ValueError):
            scores([0, 0], [0.1, 0.2])

    def test_tie_and_full_precision(self):
        self.assertEqual(choose({'z': {'ap': 0.8}, 'a': {'ap': 0.8}}), 'a')
        self.assertEqual(choose({'a': {'ap': 0.842}, 'z': {'ap': 0.843}}), 'z')

    def test_fixture_result(self):
        self.assertEqual(self.names, ('forest', 'logistic'))
        r = self.report
        self.assertEqual(choose(r['validation']), r['selected'])
        self.assertAlmostEqual(r['validation']['forest']['ap'], 0.843, places=3)
        self.assertAlmostEqual(r['test']['forest']['ap'], 0.365, places=3)
        self.assertAlmostEqual(r['test']['logistic']['ap'], 0.511, places=3)

    def test_test_changes_do_not_drive_selection(self):
        def change(rows):
            for row in rows[721:]:
                row[1] = '10'
                row[4] = str(1-int(row[4]))
        other, _, _ = self.changed(change)
        for key in ('selected', 'train', 'validation'):
            self.assertEqual(other[key], self.report[key])
        self.assertNotEqual(other['test'], self.report['test'])

    def test_validation_labels_do_not_change_fitting(self):
        def change(rows):
            for row in rows[541:721]:
                row[4] = str(1-int(row[4]))
        other, names, rows = self.changed(change)
        self.assertEqual(other['train'], self.report['train'])
        for name in set(names) & set(self.names):
            a = np.asarray(self.rows)[:, 2+self.names.index(name)]
            b = np.asarray(rows)[:, 2+names.index(name)]
            np.testing.assert_array_equal(a, b)

    def test_output_rows_reconcile_with_metrics(self):
        a = np.asarray(self.rows)
        for j, name in enumerate(self.names, 2):
            self.assertAlmostEqual(average_precision_score(a[:, 1], a[:, j]),
                                   self.report['test'][name]['ap'])
            self.assertAlmostEqual(brier_score_loss(a[:, 1], a[:, j]),
                                   self.report['test'][name]['brier'])

    def test_leaf_constraints_and_probability(self):
        x, y = self.x[TRAIN], self.y[TRAIN]
        m = models()['tree3'].fit(x, y)
        leaf = m.apply(x)
        self.assertLessEqual(m.get_depth(), 3)
        for lid in np.unique(leaf):
            take = leaf == lid
            self.assertGreaterEqual(take.sum(), 12)
            np.testing.assert_allclose(m.predict_proba(x[take])[:, 1], y[take].mean())

    def test_forest_mean_probability(self):
        m = models()['forest'].fit(self.x[TRAIN], self.y[TRAIN])
        x = self.x[VALID][:12]
        np.testing.assert_allclose(m.predict_proba(x),
                                   np.mean([t.predict_proba(x) for t in m.estimators_], axis=0))

    def test_boost_last_stage(self):
        m = models()['boost'].fit(self.x[TRAIN], self.y[TRAIN])
        x = self.x[VALID][:12]
        staged = list(m.staged_predict_proba(x))
        self.assertEqual(len(staged), m.n_estimators)
        np.testing.assert_allclose(staged[-1], m.predict_proba(x))
