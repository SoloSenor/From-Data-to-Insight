"""Compare classifiers and freeze a validation-selected decision threshold."""
import csv
import json
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, precision_recall_curve,
                             roc_auc_score, roc_curve)
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

COLUMNS = ('day', 'moisture_pct', 'airflow_index', 'repeat_check')
THRESHOLDS = (0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.70, 1.00)
FP_COST, FN_COST = 1, 6


def load(path):
    with Path(path).open(encoding='ascii', newline='') as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != COLUMNS:
            raise ValueError('Unexpected CSV columns')
        rows = list(reader)
    days = np.array([int(r['day']) for r in rows])
    if not np.array_equal(days, np.arange(1, 401)):
        raise ValueError('Expected strictly ordered days 1 through 400')
    x = np.array([[float(r[k]) for k in COLUMNS[1:3]] for r in rows])
    y = np.array([int(r['repeat_check']) for r in rows])
    if not np.isfinite(x).all() or not np.isin(y, [0, 1]).all():
        raise ValueError('Expected finite features and binary labels')
    return days, x, y


def models():
    return {'logistic': make_pipeline(StandardScaler(), LogisticRegression(C=1)),
            'knn_raw': KNeighborsClassifier(n_neighbors=11),
            'knn_scaled': make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=11))}


def positive_probability(model, x):
    column = np.flatnonzero(model.classes_ == 1)
    if column.size != 1:
        raise ValueError('Positive class missing from model')
    return model.predict_proba(x)[:, column[0]]


def decisions(scores, threshold):
    scores = np.asarray(scores, dtype=float)
    if scores.ndim != 1 or not np.all((0 <= scores) & (scores <= 1)):
        raise ValueError('Expected a vector of probabilities')
    if not 0 <= threshold <= 1:
        raise ValueError('Expected a threshold between 0 and 1')
    return (scores >= threshold).astype(int)


def _ratio(num, den):
    return num / den if den else None


def decision_metrics(y, pred):
    y, pred = np.asarray(y), np.asarray(pred)
    if y.ndim != 1 or y.shape != pred.shape or not y.size:
        raise ValueError('Expected nonempty matching vectors')
    if not np.isin(y, [0, 1]).all() or not np.isin(pred, [0, 1]).all():
        raise ValueError('Expected binary labels and predictions')
    tn, fp, fn, tp = (int(((y == a) & (pred == b)).sum())
                      for a, b in ((0, 0), (0, 1), (1, 0), (1, 1)))
    return dict(n=len(y), tn=tn, fp=fp, fn=fn, tp=tp, alerts=tp+fp,
                precision=_ratio(tp, tp+fp), recall=_ratio(tp, tp+fn),
                f1=_ratio(2*tp, 2*tp+fp+fn), accuracy=(tp+tn)/len(y),
                cost=FP_COST*fp + FN_COST*fn)


def ranking_metrics(y, scores):
    if not np.array_equal(np.unique(y), [0, 1]):
        raise ValueError('Ranking comparison requires both classes')
    return dict(roc_auc=float(roc_auc_score(y, scores)),
                average_precision=float(average_precision_score(y, scores)),
                prevalence=float(np.mean(y)))


def choose_threshold(y, scores):
    grid = [dict(threshold=t, **decision_metrics(y, decisions(scores, t))) for t in THRESHOLDS]
    # Prefer fewer missed events at equal cost, then the larger threshold.
    best = min(grid, key=lambda r: (r['cost'], r['fn'], -r['threshold']))
    return best['threshold'], grid


def study(path):
    days, x, y = load(path)
    tr, va, te = days <= 200, (days > 200) & (days <= 300), days > 300
    fitted = {k: m.fit(x[tr], y[tr]) for k, m in models().items()}
    val_scores = {k: positive_probability(m, x[va]) for k, m in fitted.items()}
    selected, grid = choose_threshold(y[va], val_scores['logistic'])
    p = positive_probability(fitted['logistic'], x[te])
    a, b = decisions(p, selected), decisions(p, 0.50)
    report = dict(synthetic=True, fit_days=[1, 200], validation_days=[201, 300],
                  test_days=[301, 400], selected_threshold=selected,
                  cost_weights=dict(fp=FP_COST, fn=FN_COST),
                  validation_ranking={k: ranking_metrics(y[va], s) for k, s in val_scores.items()},
                  validation_grid=grid, test_ranking=ranking_metrics(y[te], p),
                  test=dict(selected=decision_metrics(y[te], a),
                            default=decision_metrics(y[te], b),
                            never_alert=decision_metrics(y[te], np.zeros_like(a))))
    rows = [(int(d), int(z), float(s), int(i), int(j))
            for d, z, s, i, j in zip(days[te], y[te], p, a, b)]
    return report, rows


def export(path, out):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    report, rows = study(path)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    with (out/'predictions.csv').open('w', encoding='ascii', newline='') as handle:
        w = csv.writer(handle, lineterminator='\n')
        w.writerow(['day', 'actual', 'p_positive', 'selected_alert', 'default_alert'])
        w.writerows(rows)
    y, p = zip(*[(r[1], r[2]) for r in rows])
    fpr, tpr, _ = roc_curve(y, p)
    precision, recall, _ = precision_recall_curve(y, p)
    fig = Figure(figsize=(7.5, 3.25), layout='constrained')
    FigureCanvasAgg(fig)
    roc, pr = fig.subplots(1, 2)
    roc.plot(fpr, tpr, color='#16607c')
    roc.plot([0, 1], [0, 1], '--', color='0.6')
    roc.set(xlabel='False positive rate', ylabel='Recall', title='Test ROC')
    pr.step(recall, precision, where='post', color='#16607c')
    pr.axhline(report['test_ranking']['prevalence'], ls='--', color='0.6', label='Prevalence')
    pr.set(xlabel='Recall', ylabel='Precision', title='Test precision-recall')
    pr.legend(loc='lower left', frameon=False)
    for label, color in [('selected', '#962e27'), ('default', '#2a733e')]:
        m = report['test'][label]
        roc.scatter(m['fp'] / (m['fp'] + m['tn']), m['recall'], color=color, label=label)
        if m['precision'] is not None:
            pr.scatter(m['recall'], m['precision'], color=color)
    roc.legend(loc='lower right', frameon=False)
    fig.savefig(out/'preview.png', dpi=150)
    return report
