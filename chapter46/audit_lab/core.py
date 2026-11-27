"""Audit a frozen synthetic classifier; do not tune on the audit set."""
import csv
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = ('sensor_a', 'proxy_a', 'sensor_b', 'noise')
GROUPS = ('A', 'B', 'C')
THRESHOLD = 0.5
REFERENCE = slice(0, 720)
AUDIT = slice(720, 900)


def load(path):
    with Path(path).open(encoding='ascii', newline='') as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != ['day', 'group', *FEATURES, 'event']:
            raise ValueError('Unexpected columns')
        rows = [(int(r['day']), r['group'], *(float(r[k]) for k in FEATURES),
                 int(r['event'])) for r in reader]
    if [r[0] for r in rows] != list(range(1, 901)):
        raise ValueError('Expected consecutive days 1 to 900')
    groups = np.array([r[1] for r in rows])
    y = np.array([r[-1] for r in rows])
    x = np.array([r[2:-1] for r in rows])
    if not np.isin(groups, GROUPS).all() or not np.isin(y, [0, 1]).all():
        raise ValueError('Unexpected group or label')
    if not np.isfinite(x).all():
        raise ValueError('Expected finite features')
    return x, y, groups


def fit_model(x, y):
    return make_pipeline(StandardScaler(), LogisticRegression()).fit(x[REFERENCE], y[REFERENCE])


def local_terms(model, x):
    scaler, final = model.steps[0][1], model.steps[1][1]
    return float(final.intercept_[0]), scaler.transform(x) * final.coef_[0]


def ratio(num, den):
    return float(num / den) if den else None


def counts(y, pred):
    y, pred = np.asarray(y), np.asarray(pred)
    if y.ndim != 1 or y.shape != pred.shape or not all(
            np.isin(v, [0, 1]).all() for v in (y, pred)):
        raise ValueError('Expected aligned binary vectors')
    tn = int(((y == 0) & (pred == 0)).sum())
    fp = int(((y == 0) & (pred == 1)).sum())
    fn = int(((y == 1) & (pred == 0)).sum())
    tp = int(((y == 1) & (pred == 1)).sum())
    return dict(n=len(y), tn=tn, fp=fp, fn=fn, tp=tp, positives=tp+fn,
                fnr=ratio(fn, tp+fn), fpr=ratio(fp, fp+tn),
                precision=ratio(tp, tp+fp), error=ratio(fn+fp, len(y)))


def permutation(model, x, y, columns, repeats=24):
    if len(np.unique(y)) != 2 or repeats < 2 or not columns:
        raise ValueError('Expected both classes, columns and repeated permutations')
    baseline = average_precision_score(y, model.predict_proba(x)[:, 1])
    rng = np.random.default_rng(46)
    drops = []
    for _ in range(repeats):
        p = rng.permutation(len(x))
        shuffled = x.copy()
        shuffled[:, columns] = x[p][:, columns]
        value = average_precision_score(y, model.predict_proba(shuffled)[:, 1])
        drops.append(float(baseline - value))
    return dict(mean=float(np.mean(drops)), sd=float(np.std(drops, ddof=1)), drops=drops)


def study(path):
    x, y, group = load(path)
    model = fit_model(x, y)
    xa, ya, ga = x[AUDIT], y[AUDIT], group[AUDIT]
    p = model.predict_proba(xa)[:, 1]
    pred = (p >= THRESHOLD).astype(int)
    report = {'synthetic': True, 'threshold': THRESHOLD,
              'audit_ap': float(average_precision_score(ya, p)), 'overall': counts(ya, pred)}
    report['groups'] = {g: counts(ya[ga == g], pred[ga == g]) for g in GROUPS}
    permutations = {key: (j,) for j, key in enumerate(FEATURES)}
    permutations['a_pair'] = (0, 1)
    report['permutation'] = {key: permutation(model, xa, ya, cols)
                             for key, cols in permutations.items()}
    bias, terms = local_terms(model, xa[:1])
    report['local'] = dict(day=721, intercept=bias, terms=dict(zip(FEATURES, terms[0])),
                           raw=float(model.decision_function(xa[:1])[0]), probability=float(p[0]))
    rows = [(d, g, int(t), float(s), int(a)) for d, g, t, s, a in
            zip(range(721, 901), ga, ya, p, pred)]
    return report, rows
