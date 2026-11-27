"""Synthetic, time-ordered preprocessing and regression example."""
import csv
import json
from math import isfinite
from pathlib import Path
from statistics import median
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

HEADER = ['batch','day','intake_index','moisture','line','score']


def number(text):
    if text == '':
        return np.nan
    value = float(text)
    if not isfinite(value):
        raise ValueError('Expected a finite number or an empty field')
    return value


def load(path):
    seen = set()
    rows = []
    with Path(path).open(encoding='ascii',newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != HEADER:
            raise ValueError('Wrong header')
        for r in reader:
            if set(r) != set(HEADER) or None in r.values():
                raise ValueError('Wrong row width')
            b,d,x,m,c,y = (r[k] for k in HEADER)
            if not b or b.strip()!=b or b in seen or int(d)<1 or c.strip()!=c or not isfinite(float(y)):
                raise ValueError('Invalid key, day, category or target')
            seen.add(b)
            rows.append((b,int(d),number(x),number(m),c or np.nan,float(y)))
    return sorted(rows,key=lambda r:(r[1],r[0]))


def split(rows, validation_start=25, test_start=33):
    if validation_start>=test_start:
        raise ValueError('Time boundaries must increase')
    a = [r for r in rows if r[1]<validation_start]
    b = [r for r in rows if validation_start<=r[1]<test_start]
    c = [r for r in rows if r[1]>=test_start]
    if not all((a,b,c)):
        raise ValueError('Empty time partition')
    return a,b,c


def features(rows):
    return np.array([r[2:5] for r in rows],dtype=object).reshape(-1,3)


def target(rows):
    return [r[5] for r in rows]


def make_model(alpha=1.0):
    num = Pipeline([('fill',SimpleImputer(strategy='median')),('scale',StandardScaler())])
    cat = Pipeline([('fill',SimpleImputer(strategy='most_frequent')),
                    ('encode',OneHotEncoder(handle_unknown='ignore',sparse_output=False))])
    pre = ColumnTransformer([('num',num,[0,1]),('cat',cat,[2])],remainder='drop')
    return Pipeline([('pre',pre),('reg',Ridge(alpha=alpha))])


def fit(rows, alpha=1.0):
    x = features(rows)
    if (not len(x) or any(np.isnan(x[:,i].astype(float)).all() for i in (0,1))
            or not any(isinstance(v,str) for v in x[:,2])):
        raise ValueError('A training feature has no observed values')
    return make_model(alpha).fit(x,target(rows))


def audit(rows, model):
    x = features(rows)
    pre = model.named_steps['pre'].named_transformers_
    num,cat = pre['num'].named_steps,pre['cat'].named_steps
    cats = cat['encode'].categories_[0].tolist()
    return dict(rows=len(x),numeric_missing=[int(np.isnan(x[:,i].astype(float)).sum()) for i in (0,1)],
                category_missing=sum(not isinstance(v,str) for v in x[:,2]),
                category_unseen=sum(isinstance(v,str) and v not in cats for v in x[:,2]),
                learned_medians=num['fill'].statistics_.tolist(),
                learned_scale_means=num['scale'].mean_.tolist(),
                learned_category=cat['fill'].statistics_.tolist(),learned_categories=cats)


def run(path,out):
    train,val,test = split(load(path))
    baseline = median(target(train))
    pool = {a:fit(train,a) for a in (1.0,10.0)}
    valid = {a:float(mean_absolute_error(target(val),m.predict(features(val)))) for a,m in pool.items()}
    alpha = min(valid,key=valid.get)
    model = pool[alpha]
    pred = model.predict(features(test))
    obs = target(test)
    report = dict(synthetic=True,validation_start_day=25,test_start_day=33,train=audit(train,model),
                  validation=audit(val,model),test=audit(test,model),validation_mae=valid,selected_alpha=alpha,
                  test_mae=float(mean_absolute_error(obs,pred)),
                  test_baseline_mae=float(mean_absolute_error(obs,[baseline]*len(obs))),
                  baseline=baseline,refit_after_validation=False)
    out = Path(out)
    out.mkdir(parents=True,exist_ok=True)
    (out/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='ascii')
    with (out/'test-predictions.csv').open('w',encoding='ascii',newline='') as f:
        w = csv.writer(f)
        w.writerow(['batch','day','line','actual','prediction','actual_minus_prediction'])
        for r,p in zip(test,pred):
            w.writerow([r[0],r[1],r[4] if isinstance(r[4],str) else '',r[5],p,r[5]-p])
    from matplotlib.figure import Figure
    fig = Figure(figsize=(7.5,3.1),layout='constrained')
    ax = fig.subplots()
    days = [r[1] for r in test]
    ax.plot(days,obs,'o-',label='Observed')
    ax.plot(days,pred,'s--',label='Locked pipeline')
    ax.axhline(baseline,color='0.4',linestyle=':',label='Training median')
    for d,r in zip(days,test):
        if isinstance(r[4],str) and r[4] not in report['train']['learned_categories']:
            ax.axvline(d,color='0.8',lw=0.7,zorder=0)
    ax.set(xlabel='Test day',ylabel='Synthetic score',title='Forward test (vertical lines: unseen category)')
    ax.legend(ncol=3,fontsize=8)
    fig.savefig(out/'preview.png',dpi=140)
    return report
