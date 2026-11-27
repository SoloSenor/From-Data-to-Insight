import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from classification_lab.core import (THRESHOLDS, choose_threshold, decision_metrics,
                                     decisions, load, models, positive_probability,
                                     ranking_metrics, study)

PATH = Path('data/batches.csv')


def changed_study(transform):
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/'modified.csv'
        with PATH.open(newline='') as handle:
            records = list(csv.reader(handle))
        transform(records)
        with path.open('w', newline='') as handle:
            csv.writer(handle).writerows(records)
        return study(path)


class ClassificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report, cls.rows = study(PATH)

    def test_threshold_includes_tie_and_endpoints(self):
        self.assertEqual(decisions([0, 0.249, 0.25, 1], 0.25).tolist(), [0, 0, 1, 1])
        self.assertEqual(decisions([0, 1], 0).tolist(), [1, 1])
        self.assertEqual(decisions([0, 1], 1).tolist(), [0, 1])

    def test_invalid_scores(self):
        for vals, t in [([np.nan], 0.5), ([1.01], 0.5), ([-0.01], 0.5),
                        ([[0.2]], 0.5), ([0.2], 2), ([0.2], np.nan)]:
            with self.subTest(vals=vals, threshold=t), self.assertRaises(ValueError):
                decisions(vals, t)

    def test_undefined_metric_policy(self):
        a = decision_metrics([0, 1], [0, 0])
        self.assertIsNone(a['precision'])
        self.assertEqual(a['recall'], 0)
        self.assertEqual(a['f1'], 0)
        b = decision_metrics([0, 0], [0, 0])
        self.assertIsNone(b['recall'])
        self.assertIsNone(b['f1'])

    def test_invalid_label_vectors(self):
        for y, a in [([1], [1, 0]), ([], []), ([[1]], [[1]]), ([2], [0]), ([1], [2])]:
            with self.subTest(y=y, pred=a), self.assertRaises(ValueError):
                decision_metrics(y, a)

    def test_confusion_and_metrics_match_sklearn(self):
        _, y, _, a, b = np.array(self.rows).T
        for pred in (a, b):
            d = decision_metrics(y, pred)
            self.assertEqual([d[k] for k in ('tn', 'fp', 'fn', 'tp')],
                             confusion_matrix(y, pred, labels=[0, 1]).ravel().tolist())
            self.assertAlmostEqual(d['precision'], precision_score(y, pred))
            self.assertAlmostEqual(d['recall'], recall_score(y, pred))
            self.assertAlmostEqual(d['f1'], f1_score(y, pred))
            self.assertEqual(d['cost'], d['fp'] + 6*d['fn'])

    def test_rank_ties(self):
        self.assertEqual(ranking_metrics([1, 0], [0.5, 0.5])['roc_auc'], 0.5)
        self.assertEqual(ranking_metrics([1, 0], [0.5, 0.5])['average_precision'], 0.5)
        with self.assertRaises(ValueError):
            ranking_metrics([0, 0], [0.1, 0.2])

    def test_tie_break_fewer_misses(self):
        selected, grid = choose_threshold([1] + [0]*6, [0.20]*7)
        self.assertEqual(selected, 0.20)
        self.assertEqual({r['cost'] for r in grid}, {6})

    def test_grid_choice(self):
        r = self.report
        g = r['validation_grid']
        self.assertEqual(tuple(m['threshold'] for m in g), THRESHOLDS)
        expected = min(g, key=lambda m: (m['cost'], m['fn'], -m['threshold']))
        self.assertEqual(r['selected_threshold'], expected['threshold'])
        self.assertEqual((expected['threshold'], expected['cost']), (0.25, 31))

    def test_test_changes_do_not_affect_selection(self):
        def change(rows):
            for row in rows[301:]:
                row[1] = '10'
                row[3] = str(1-int(row[3]))
        other, _ = changed_study(change)
        for key in ('selected_threshold', 'validation_ranking', 'validation_grid'):
            self.assertEqual(self.report[key], other[key])
        self.assertNotEqual(self.report['test'], other['test'])

    def test_validation_labels_do_not_change_probabilities(self):
        def change(rows):
            for row in rows[201:301]:
                row[3] = str(1-int(row[3]))
        _, other = changed_study(change)
        self.assertEqual([r[:3] for r in self.rows], [r[:3] for r in other])

    def test_scaler_and_positive_column(self):
        _, x, y = load(PATH)
        fitted = models()['logistic'].fit(x[:200], y[:200])
        np.testing.assert_allclose(fitted[0].mean_, x[:200].mean(axis=0))
        np.testing.assert_allclose(positive_probability(fitted, x[300:]),
                                   fitted.predict_proba(x[300:])[:, 1])

    def test_test_policy_references(self):
        self.assertEqual([r[0] for r in self.rows], list(range(301, 401)))
        observed = [(m['cost'], m['alerts'], m['fn']) for m in self.report['test'].values()]
        self.assertEqual(observed, [(55, 32, 7), (75, 17, 12), (156, 0, 26)])
        self.assertAlmostEqual(self.report['test_ranking']['roc_auc'], 0.8664241164)
        self.assertAlmostEqual(self.report['test_ranking']['average_precision'], 0.7580824930)

    def test_bad_csv_rows(self):
        for col, value in ((0, '2'), (1, 'NaN'), (3, '3')):
            def change(rows):
                rows[1][col] = value
            with self.subTest(col=col), self.assertRaises(ValueError):
                changed_study(change)
