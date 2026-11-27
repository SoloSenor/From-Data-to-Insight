"""Temporal model selection; the final window is not passed to the search."""
import csv
import json
from math import isfinite
from pathlib import Path
from statistics import median

import numpy as np
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

HEADER = ('batch', 'day', 'intake', 'moisture', 'score', 'label_day')
ALPHAS = (0.1, 1.0, 10.0, 100.0)
TEST_START = 81
GAP = 2


def load(path):
    rows, seen = [], set()
    with Path(path).open(encoding='ascii', newline='') as stream:
        r = csv.DictReader(stream)
        if tuple(r.fieldnames or ()) != HEADER:
            raise ValueError('Unexpected schema')
        for row in r:
            if None in row or None in row.values():
                raise ValueError('Wrong row width')
            b, d, x, m, y, ready = (row[n] for n in HEADER)
            d, ready = int(d), int(ready)
            vals = tuple(map(float, (x, m, y)))
            if not b or b.strip()!=b or b in seen or d<1 or ready!=d+GAP or not all(map(isfinite, vals)):
                raise ValueError('Invalid record')
            rows.append((b, d, *vals, ready))
            seen.add(b)
    rows.sort(key=lambda r: r[1])
    if not rows or [r[1] for r in rows] != list(range(1,len(rows)+1)):
        raise ValueError('Expected contiguous days, one record per day')
    return rows


def partition(rows):
    dev = [r for r in rows if r[1]<TEST_START and r[5]<TEST_START]
    embargo = [r for r in rows if r[1]<TEST_START<=r[5]]
    test = [r for r in rows if r[1]>=TEST_START]
    if not dev or not test:
        raise ValueError('Empty development or test window')
    return dev, embargo, test


def features(rows):
    return np.array([r[2:4] for r in rows],dtype=float).reshape(-1,2)


def target(rows):
    return np.array([r[4] for r in rows],dtype=float)


def interaction(x):
    a,b = (x[:,0]-10)/4, (x[:,1]-8)/2
    return np.column_stack((x,a*b))


def make_model(alpha=1.0):
    return Pipeline([('build',FunctionTransformer(interaction,validate=True)),
                     ('scale',StandardScaler()),('reg',Ridge(alpha=alpha))])


def folds():
    return TimeSeriesSplit(n_splits=4,test_size=12,gap=GAP)


def tune(dev):
    x,y = features(dev),target(dev)
    windows = list(folds().split(x))
    audit = []
    for tr,va in windows:
        first = dev[va[0]][1]
        if max(dev[i][5] for i in tr)>=first:
            raise ValueError('Training label unavailable at cutoff')
        audit.append(dict(train_start=dev[tr[0]][1],train_end=dev[tr[-1]][1],
                          last_train_label_day=max(dev[i][5] for i in tr),
                          validation_start=first,validation_end=dev[va[-1]][1],
                          train_rows=len(tr),validation_rows=len(va),
                          baseline_mae=float(np.mean(np.abs(y[va]-median(y[tr]))))))
    search = GridSearchCV(make_model(),{'reg__alpha':list(ALPHAS)},cv=windows,
                          scoring='neg_mean_absolute_error',refit=False,error_score='raise',n_jobs=1)
    search.fit(x,y)
    c = search.cv_results_
    scores = []
    for i,p in enumerate(c['params']):
        errors = [-float(c[f'split{j}_test_score'][i]) for j in range(len(windows))]
        scores.append(dict(alpha=p['reg__alpha'],fold_mae=errors,mean_mae=-float(c['mean_test_score'][i]),
                           std_mae=float(c['std_test_score'][i]),rank=int(c['rank_test_score'][i])))
    return float(search.best_params_['reg__alpha']), audit, scores


def run(path,out):
    dev, gap, test = partition(load(path))
    alpha, audit, scores = tune(dev)
    model = make_model(alpha).fit(features(dev),target(dev))
    actual = target(test)
    pred = model.predict(features(test))
    baseline = float(median(target(dev)))
    report = dict(synthetic=True,development_rows=len(dev),test_rows=len(test),
                  gap_days=[r[1] for r in gap],test_start=TEST_START, selected_alpha=alpha,
                  validation_folds=audit,candidates=scores,final_fit_rows=len(dev),
                  final_scale_means=model.named_steps['scale'].mean_.tolist(),
                  baseline=baseline,test_mae=float(np.mean(np.abs(actual-pred))),
                  test_baseline_mae=float(np.mean(np.abs(actual-baseline))))
    out = Path(out)
    out.mkdir(parents=True,exist_ok=True)
    (out/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='ascii')
    with (out/'test-predictions.csv').open('w',encoding='ascii',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['batch','day','observed','prediction','observed_minus_prediction'])
        for row,a,p in zip(test,actual,pred):
            w.writerow([row[0],row[1],a,p,a-p])
    from matplotlib.figure import Figure
    fig = Figure(figsize=(7.4,3.05),layout='constrained')
    ax = fig.subplots()
    winner = next(r for r in scores if r['alpha']==alpha)
    ids = list(range(1,len(audit)+1))
    ax.plot(ids,winner['fold_mae'],'o-',label=f'Ridge alpha={alpha:g}')
    ax.plot(ids,[r['baseline_mae'] for r in audit],'s--',label='Training median')
    ax.set(xticks=ids,xlabel='Temporal fold',ylabel='Validation MAE',title='Synthetic data: validation error by window')
    ax.legend()
    fig.savefig(out/'preview.png',dpi=140)
    return report
