"""Time-ordered synthetic feature-engineering lab."""
import csv
import json
from math import isfinite
from pathlib import Path
from statistics import median

import numpy as np
from sklearn.feature_selection import SelectKBest, f_regression
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

RAW = ('intake', 'moisture', 'dust_proxy', 'vibration', 'ambient')
DERIVED = ('centered_interaction', 'intake_squared', 'moisture_squared')
HEADER = ('batch', 'day', *RAW, 'score', 'recheck_score')
CANDIDATES = ('raw', 'engineered_all', 'engineered_k3')


def load(path):
    rows, seen = [], set()
    with Path(path).open(encoding='ascii', newline='') as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != HEADER:
            raise ValueError('Unexpected schema')
        for row in reader:
            if None in row or None in row.values():
                raise ValueError('Wrong row width')
            batch, day = row['batch'], int(row['day'])
            vals = tuple(float(row[n]) for n in (*RAW, 'score'))
            if not batch or batch.strip() != batch or batch in seen or day < 1:
                raise ValueError('Invalid batch or day')
            if not all(map(isfinite, vals)):
                raise ValueError('Nonfinite modeling value')
            seen.add(batch)
            rows.append((batch, day, *vals))
    return sorted(rows, key=lambda r: (r[1], r[0]))


def split(rows, validation_start=43, test_start=58):
    if validation_start >= test_start:
        raise ValueError('Time boundaries must increase')
    a = [r for r in rows if r[1] < validation_start]
    b = [r for r in rows if validation_start <= r[1] < test_start]
    c = [r for r in rows if r[1] >= test_start]
    if not all((a, b, c)):
        raise ValueError('Empty time window')
    return a, b, c


def features(rows):
    return np.asarray([r[2:7] for r in rows], dtype=float).reshape(-1, len(RAW))


def target(rows):
    return np.asarray([r[7] for r in rows], dtype=float)


def engineer(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or x.shape[1] != len(RAW):
        raise ValueError('Expected five raw columns in order')
    # These reference values are fixed by the synthetic scenario, not learned.
    a, b = (x[:, 0]-10)/4, (x[:, 1]-8)/2
    return np.column_stack((x, a*b, a*a, b*b))


def make_model(name):
    if name not in CANDIDATES:
        raise ValueError('Unknown candidate')
    transform = ('passthrough' if name == 'raw' else
                 FunctionTransformer(engineer, validate=True))
    select = (SelectKBest(f_regression, k=3) if name == 'engineered_k3'
              else 'passthrough')
    return Pipeline([('build', transform), ('scale', StandardScaler()),
                     ('select', select), ('reg', Ridge(alpha=1.0))])


def selected_names(name, model):
    names = RAW if name == 'raw' else RAW + DERIVED
    if name != 'engineered_k3':
        return list(names)
    mask = model.named_steps['select'].get_support()
    return [n for n, keep in zip(names, mask) if keep]


def run(path, out):
    train, val, test = split(load(path))
    x, y = features(train), target(train)
    xv, yv = features(val), target(val)
    pool = {n: make_model(n).fit(x, y) for n in CANDIDATES}
    val_mae = {n: float(mean_absolute_error(yv, m.predict(xv))) for n, m in pool.items()}
    winner = min(CANDIDATES, key=val_mae.get)
    observed = target(test)
    pred = pool[winner].predict(features(test))
    baseline = float(median(y))
    d = dict(synthetic=True, counts=dict(train=len(train), validation=len(val), test=len(test)),
             validation_start=43, test_start=58, disallowed_feature='recheck_score',
             validation_mae=val_mae, winner=winner, refit_after_validation=False,
             selected_by_candidate={n: selected_names(n, m) for n, m in pool.items()},
             k3_training_scores=dict(zip(RAW+DERIVED, pool['engineered_k3'].named_steps['select'].scores_.tolist())),
             test_mae=float(mean_absolute_error(observed, pred)),
             baseline=baseline, test_baseline_mae=float(np.mean(np.abs(observed-baseline))))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out/'report.json').write_text(json.dumps(d, indent=2, allow_nan=False)+'\n', encoding='ascii')
    with (out/'test-predictions.csv').open('w', encoding='ascii', newline='') as stream:
        w = csv.writer(stream, lineterminator='\n')
        w.writerow(['batch', 'day', 'observed', 'prediction', 'observed_minus_prediction'])
        for r, y, p in zip(test, observed, pred):
            w.writerow([r[0], r[1], y, p, y-p])
    from matplotlib.figure import Figure
    fig = Figure(figsize=(7.4, 3.0), layout='constrained')
    ax = fig.subplots()
    labels = ('Raw', 'Engineered all', 'Engineered K=3')
    bars = ax.bar(labels, list(val_mae.values()), color=['#277a66' if n==winner else '#50779e' for n in CANDIDATES])
    ax.bar_label(bars, fmt='%.3f', padding=3)
    ax.set(ylim=(0, 1.18*max(val_mae.values())), ylabel='Validation MAE', title='Synthetic data: feature candidates (validation only)')
    fig.savefig(out/'preview.png', dpi=140)
    return d
