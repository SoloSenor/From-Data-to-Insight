"""Fit and audit synthetic chronological regression models."""
import csv
import json
from pathlib import Path

import numpy as np
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = ('moisture', 'binder', 'proxy', 'shift_b')
COLUMNS = ('day', 'shift', 'moisture', 'binder', 'proxy', 'strength')


def load(path):
    with Path(path).open(encoding='ascii', newline='') as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != COLUMNS:
            raise ValueError('Unexpected columns')
        rows = list(reader)
    days = np.array([int(r['day']) for r in rows])
    if not np.array_equal(days, np.arange(1, 109)):
        raise ValueError('Expected strictly ordered days 1 through 108')
    shift = np.array([r['shift'] for r in rows])
    if not np.isin(shift, ['A', 'B']).all():
        raise ValueError('Unknown shift')
    x = np.array([[float(r[k]) for k in FEATURES[:3]] + [int(r['shift'] == 'B')]
                  for r in rows])
    y = np.array([float(r['strength']) for r in rows])
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError('Non-finite measurement')
    return days, shift, x, y


def models():
    return {'median': DummyRegressor(strategy='median'),
            'ols': make_pipeline(StandardScaler(), LinearRegression()),
            'ridge': make_pipeline(StandardScaler(), Ridge(alpha=4)),
            'lasso': make_pipeline(StandardScaler(), Lasso(alpha=0.14, max_iter=20000))}


def metrics(y, pred):
    y, pred = np.asarray(y, dtype=float), np.asarray(pred, dtype=float)
    if y.ndim != 1 or y.shape != pred.shape:
        raise ValueError('Expected matching one-dimensional arrays')
    if not (np.isfinite(y).all() and np.isfinite(pred).all()):
        raise ValueError('Expected finite values')
    if not y.size:
        return dict(n=0, mae=None, rmse=None, r2=None, bias=None)
    err = pred - y
    mse = float(np.mean(err ** 2))
    var = float(np.mean((y - y.mean()) ** 2))
    return dict(n=len(y), mae=float(np.mean(abs(err))), rmse=float(np.sqrt(mse)),
                r2=1 - mse / var if len(y) >= 2 and var > 0 else None,
                bias=float(np.mean(err)))


def gradient(x, y, w, b):
    x, y, w = np.asarray(x), np.asarray(y), np.asarray(w)
    if x.ndim != 2 or y.shape != (len(x),) or w.shape != (x.shape[1],) or not len(x):
        raise ValueError('Invalid gradient shapes')
    residual = x @ w + b - y
    return np.mean(residual ** 2) / 2, x.T @ residual / len(y), residual.mean()


def audit(shift, moisture, y, pred, lo, hi):
    inside = (lo <= moisture) & (moisture <= hi)
    masks = {'all': np.ones(len(y), dtype=bool), 'inside': inside, 'outside': ~inside,
             'shift_A': shift == 'A', 'shift_B': shift == 'B'}
    return {name: metrics(y[m], pred[m]) for name, m in masks.items()}


def study(path):
    days, shift, x, y = load(path)
    fit, val, dev, test = days <= 60, (days > 60) & (days <= 78), days <= 78, days > 78
    candidates = models()
    scores = {k: metrics(y[val], m.fit(x[fit], y[fit]).predict(x[val]))
              for k, m in candidates.items()}
    chosen = min(('ols', 'ridge', 'lasso'), key=lambda k: (scores[k]['mae'], k))
    fitted = models()[chosen].fit(x[dev], y[dev])
    pred = fitted.predict(x[test])
    baseline = models()['median'].fit(x[dev], y[dev]).predict(x[test])
    lo, hi = float(x[dev, 0].min()), float(x[dev, 0].max())
    report = dict(synthetic=True, selected=chosen, validation=scores,
                  days={'fit': [1, 60], 'validation': [61, 78], 'test': [79, 108]},
                  moisture_bounds=[lo, hi],
                  test=audit(shift[test], x[test, 0], y[test], pred, lo, hi),
                  baseline_test=audit(shift[test], x[test, 0], y[test], baseline, lo, hi),
                  standardized_coefficients=dict(zip(FEATURES, map(float, fitted[-1].coef_))))
    rows = [(int(d), str(s), float(m), 'inside' if lo <= m <= hi else 'outside',
             float(a), float(p), float(p - a), float(b))
            for d, s, m, a, p, b in zip(days[test], shift[test], x[test, 0], y[test], pred, baseline)]
    return report, rows


def export(path, output):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    report, rows = study(path)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    with (output / 'predictions.csv').open('w', encoding='ascii', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(['day', 'shift', 'moisture', 'domain', 'actual', 'prediction',
                         'residual', 'baseline'])
        writer.writerows(rows)
    (output / 'report.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    fig = Figure(figsize=(7.2, 3.0), layout='constrained')
    FigureCanvasAgg(fig)
    ax = fig.subplots()
    for group, color in [('inside', '#21618c'), ('outside', '#a93226')]:
        points = [(r[2], r[6]) for r in rows if r[3] == group]
        ax.scatter(*zip(*points), label=group, color=color)
    ax.axhline(0, color='0.35', linewidth=1)
    ax.axvspan(*report['moisture_bounds'], color='#21618c', alpha=0.09)
    ax.set(xlabel='Moisture (%)', ylabel='Prediction minus actual',
           title='Test residuals on synthetic data')
    ax.legend(frameon=False)
    fig.savefig(output / 'preview.png', dpi=150)
    return report
