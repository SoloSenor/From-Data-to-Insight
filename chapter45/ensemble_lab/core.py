"""Train fixed candidates, select on validation AP, and audit on test."""
import csv
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.tree import DecisionTreeClassifier

FEATURES = ('sensor_a', 'sensor_b', 'noise')
TRAIN = slice(0, 540)
VALID = slice(540, 720)
TEST = slice(720, 900)


def load(path):
    with Path(path).open(encoding='ascii', newline='') as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != ['day', *FEATURES, 'event']:
            raise ValueError('Unexpected columns')
        rows = [(int(r['day']), *(float(r[k]) for k in FEATURES), int(r['event']))
                for r in reader]
    if len(rows) != 900 or [r[0] for r in rows] != list(range(1, 901)):
        raise ValueError('Expected consecutive days 1 to 900')
    if not all(r[-1] in (0, 1) for r in rows):
        raise ValueError('Expected binary labels')
    x = np.array([r[1:-1] for r in rows])
    if not np.isfinite(x).all():
        raise ValueError('Expected finite features')
    return x, np.array([r[-1] for r in rows])


def gini(labels):
    labels = np.asarray(labels)
    if labels.ndim != 1 or not labels.size or not np.isin(labels, [0, 1]).all():
        raise ValueError('Expected nonempty binary labels')
    p = labels.mean()
    return float(2 * p * (1 - p))


def models():
    return {
        'logistic': LogisticRegression(),
        'tree3': DecisionTreeClassifier(max_depth=3, min_samples_leaf=12, random_state=45),
        'tree_full': DecisionTreeClassifier(random_state=45),
        'forest': RandomForestClassifier(n_estimators=120, min_samples_leaf=8,
                                         max_features='sqrt', random_state=45, n_jobs=1),
        'boost': GradientBoostingClassifier(n_estimators=120, learning_rate=0.05,
                                            max_depth=2, min_samples_leaf=12,
                                            random_state=45),
    }


def scores(y, p):
    if len(np.unique(y)) != 2:
        raise ValueError('Both classes are required')
    return {'ap': float(average_precision_score(y, p)),
            'auc': float(roc_auc_score(y, p)),
            'brier': float(brier_score_loss(y, p))}


def choose(validation):
    # Use full precision; the predeclared tie rule is label order.
    return min(validation, key=lambda name: (-validation[name]['ap'], name))


def study(path):
    x, y = load(path)
    fitted = {k: m.fit(x[TRAIN], y[TRAIN]) for k, m in models().items()}
    train = {k: scores(y[TRAIN], m.predict_proba(x[TRAIN])[:, 1])
             for k, m in fitted.items()}
    validation = {k: scores(y[VALID], m.predict_proba(x[VALID])[:, 1])
                  for k, m in fitted.items()}
    selected = choose(validation)
    names = tuple(dict.fromkeys((selected, 'logistic')))
    p = {k: fitted[k].predict_proba(x[TEST])[:, 1] for k in names}
    test = {k: scores(y[TEST], p[k]) for k in names}
    prevalence = {k: float(y[s].mean()) for k, s in
                  [('train', TRAIN), ('validation', VALID), ('test', TEST)]}
    report = {'synthetic': True, 'selected': selected, 'train': train,
              'validation': validation, 'test': test, 'prevalence': prevalence}
    rows = [(day, int(label), *probs) for day, label, *probs in
            zip(range(721, 901), y[TEST], *(p[k] for k in names))]
    return report, names, rows
