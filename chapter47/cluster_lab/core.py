"""Reference-only fitting and forward evaluation for a synthetic study."""
import csv
from itertools import combinations
from pathlib import Path

import numpy as np
from sklearn.cluster import AgglomerativeClustering, DBSCAN, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = ('moisture', 'sensor_proxy', 'strength_signal', 'aux_counter')
REF = slice(0, 420)
FORWARD = slice(420, 600)
KS = (2, 3, 4, 5, 6)
SEEDS = (47, 48, 49, 50)


def load(path):
    with Path(path).open(encoding='ascii', newline='') as file:
        reader = csv.reader(file)
        if next(reader, []) != ['day', *FEATURES]:
            raise ValueError('Invalid header')
        rows = list(reader)
    if len(rows) != 600 or any(len(r) != 5 for r in rows):
        raise ValueError('Expected 600 rows with five fields')
    if [int(r[0]) for r in rows] != list(range(1, 601)):
        raise ValueError('Expected ordered unique days')
    x = np.asarray([r[1:] for r in rows], dtype=float)
    if not np.isfinite(x).all():
        raise ValueError('Non-finite input')
    return x


def safe_silhouette(x, labels):
    n = len(np.unique(labels))
    return float(silhouette_score(x, labels)) if 2 <= n < len(x) else None


def kmeans(k, seed=47):
    return KMeans(n_clusters=k, n_init=20, random_state=seed)


def choose(x):
    scaler = StandardScaler().fit(x[REF])
    z = scaler.transform(x[REF])
    trials = []
    for k in KS:
        labels = [kmeans(k, seed).fit_predict(z) for seed in SEEDS]
        aris = [adjusted_rand_score(a, b) for a, b in combinations(labels, 2)]
        trials.append(dict(k=k, silhouette=safe_silhouette(z, labels[0]),
                           min_seed_ari=float(min(aris))))
    valid = [r for r in trials if r['silhouette'] is not None]
    if not valid:
        raise ValueError('No valid reference silhouette')
    best = max(valid, key=lambda r: (r['silhouette'], -r['k']))
    return scaler, best['k'], trials


def study(x):
    scaler, k, trials = choose(x)
    z = scaler.transform(x)
    ref, forward = z[REF], z[FORWARD]
    model = kmeans(k).fit(ref)
    raw_model = kmeans(k).fit(x[REF])
    projected = make_pipeline(PCA(n_components=2, svd_solver='full'), kmeans(k)).fit(ref)
    pca = projected[0]
    raw_labels = raw_model.predict(x[FORWARD])
    scaled_labels = model.predict(forward)
    pca_labels = projected.predict(forward)
    ward_labels = AgglomerativeClustering(n_clusters=k, linkage='ward').fit_predict(ref)
    db_labels = DBSCAN(eps=0.55, min_samples=8).fit_predict(ref)
    retained = db_labels != -1
    views = {name: safe_silhouette(forward, labels) for name, labels in
             [('raw_kmeans', raw_labels), ('scaled_kmeans', scaled_labels),
              ('pca2_kmeans', pca_labels)]}
    report = dict(
        design='synthetic', reference_days=[1, 420], forward_days=[421, 600],
        selection='max reference silhouette; ties favor smaller k',
        selected_k=k, reference_trials=trials, features=list(FEATURES),
        forward_silhouette_in_scaled_4d=views,
        raw_scaled_forward_ari=float(adjusted_rand_score(raw_labels, scaled_labels)),
        scaled_pca2_forward_ari=float(adjusted_rand_score(scaled_labels, pca_labels)),
        pca2_variance_ratio=pca.explained_variance_ratio_.tolist(),
        ward_reference_silhouette=safe_silhouette(ref, ward_labels),
        dbscan_reference=dict(eps=0.55, min_samples=8, noise=int((~retained).sum()),
                              n=len(ref), clusters=len(set(db_labels[retained])),
                              retained_silhouette=safe_silhouette(ref[retained], db_labels[retained])),
        scaled_centers_original_units=scaler.inverse_transform(model.cluster_centers_).tolist(),
        forward_scaled_counts=np.bincount(scaled_labels, minlength=k).tolist(),
    )
    return report, pca.transform(forward), np.column_stack((raw_labels, scaled_labels, pca_labels))
