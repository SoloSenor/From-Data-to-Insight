import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler
from cluster_lab.core import (REF, FORWARD, KS, choose, kmeans, load,
                              safe_silhouette, study)

PATH = Path('data/batches.csv')


class ClusterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x = load(PATH)
        cls.report, cls.coords, cls.labels = study(cls.x)
        cls.sc, cls.k, cls.trials = choose(cls.x)

    def test_shapes(self):
        self.assertEqual(self.x.shape, (600, 4))
        self.assertEqual(self.coords.shape, (180, 2))
        self.assertEqual(self.labels.shape, (180, 3))

    def test_trials_and_selection(self):
        self.assertEqual([r['k'] for r in self.trials], list(KS))
        self.assertEqual(self.k, max(self.trials, key=lambda r: r['silhouette'])['k'])
        self.assertEqual(self.k, 3)

    def test_reference_scaler(self):
        np.testing.assert_allclose(self.sc.mean_, self.x[REF].mean(axis=0))
        np.testing.assert_allclose(self.sc.scale_, self.x[REF].std(axis=0))

    def test_future_cannot_change_fitted_results(self):
        altered = self.x.copy()
        altered[FORWARD] *= 1.5
        other, _, _ = study(altered)
        for key in ('reference_trials', 'selected_k', 'pca2_variance_ratio',
                    'scaled_centers_original_units', 'dbscan_reference'):
            self.assertEqual(other[key], self.report[key], key)

    def test_forward_all_scored_in_same_geometry(self):
        z = self.sc.transform(self.x[FORWARD])
        scores = self.report['forward_silhouette_in_scaled_4d']
        for i, key in enumerate(('raw_kmeans', 'scaled_kmeans', 'pca2_kmeans')):
            self.assertAlmostEqual(scores[key], silhouette_score(z, self.labels[:, i]))
        self.assertEqual([round(v, 3) for v in scores.values()], [0.100, 0.509, 0.469])

    def test_kmeans_predict_nearest_center(self):
        ref, future = (self.sc.transform(self.x[s]) for s in (REF, FORWARD))
        model = kmeans(self.k).fit(ref)
        distances = np.linalg.norm(future[:, None, :] - model.cluster_centers_, axis=2)
        np.testing.assert_array_equal(distances.argmin(axis=1), self.labels[:, 1])

    def test_reported_counts(self):
        self.assertEqual(self.report['forward_scaled_counts'], [61, 61, 58])
        self.assertEqual(self.report['dbscan_reference']['noise'], 48)
        self.assertEqual(self.report['dbscan_reference']['n'], 420)

    def test_partition_scores(self):
        a, b, c = self.labels.T
        self.assertAlmostEqual(adjusted_rand_score(a, b), self.report['raw_scaled_forward_ari'])
        self.assertAlmostEqual(adjusted_rand_score(b, c), self.report['scaled_pca2_forward_ari'])
        self.assertAlmostEqual(adjusted_rand_score(b, (b+1) % self.k), 1)

    def test_pca_from_reference_covariance(self):
        ref = self.sc.transform(self.x[REF])
        e = np.linalg.eigvalsh(np.cov(ref.T))[::-1]
        np.testing.assert_allclose(e[:2]/e.sum(), self.report['pca2_variance_ratio'])
        self.assertAlmostEqual(sum(self.report['pca2_variance_ratio']), .770, places=3)

    def test_no_silhouette_defined_at_boundaries(self):
        for labels in ([], [0], [0, 0, 0], [0, 1, 2]):
            self.assertIsNone(safe_silhouette(np.zeros((len(labels), 2)), labels))

    def test_constant_column_scaling(self):
        x = np.array([[2, 1], [2, 3], [2, 5]])
        sc = StandardScaler().fit(x)
        self.assertEqual(sc.scale_[0], 1)
        np.testing.assert_array_equal(sc.transform(x)[:, 0], 0)

    def test_reject_invalid_records(self):
        with PATH.open(newline='') as file:
            rows = list(csv.reader(file))
        for row, col, val in ((0, 0, 'id'), (1, 0, '0'), (2, 2, 'nan')):
            with self.subTest(row=row, col=col), TemporaryDirectory() as temp:
                p = Path(temp)/'bad.csv'
                bad = [r.copy() for r in rows]
                bad[row][col] = val
                with p.open('w', newline='') as f:
                    csv.writer(f).writerows(bad)
                with self.assertRaises(ValueError):
                    load(p)

    def test_study_does_not_change_inputs(self):
        x = self.x.copy()
        study(x)
        np.testing.assert_array_equal(x, self.x)
