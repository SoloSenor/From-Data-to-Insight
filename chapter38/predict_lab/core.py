"""Predict a synthetic final score at the intake decision time."""
import csv
import json
import math
from pathlib import Path
import numpy as np

FIELDS = ['batch','day','intake_index','final_score','final_recheck']
AVAILABLE = {'intake_index':0,'final_score':1,'final_recheck':1}


def check_features(names, cutoff=0):
    if not names or len(set(names)) != len(names):
        raise ValueError('Expected distinct features')
    for name in names:
        if name not in AVAILABLE or name == 'final_score' or AVAILABLE[name] > cutoff:
            raise ValueError(f'Feature not allowed: {name}')
    return tuple(names)


def load(path):
    out = []
    seen = set()
    with Path(path).open(encoding='ascii', newline='') as f:
        r = csv.DictReader(f)
        if r.fieldnames != FIELDS:
            raise ValueError('Unexpected columns')
        for row in r:
            if set(row)!=set(FIELDS) or None in row.values():
                raise ValueError('Invalid row width')
            k = row['batch']
            day = int(row['day'])
            vals = [float(row[s]) for s in FIELDS[2:]]
            if not k.strip() or k != k.strip() or k in seen or day<1 or not all(map(math.isfinite,vals)):
                raise ValueError('Invalid batch or value')
            seen.add(k)
            out.append((k,day,*vals))
    return sorted(out,key=lambda r:(r[1],r[0]))


def split(rows, evaluation_day, lag=1):
    if type(evaluation_day) is not int or type(lag) is not int or lag<0:
        raise ValueError('Invalid time boundary')
    train = [r for r in rows if r[1]+lag < evaluation_day]
    test = [r for r in rows if r[1]>=evaluation_day]
    if len(train)<2 or not test:
        raise ValueError('Insufficient train or evaluation rows')
    return train,test


def mae(y, predicted):
    y,p = (np.asarray(a,dtype=float) for a in (y,predicted))
    if y.ndim!=1 or y.shape!=p.shape or not y.size or not np.isfinite(y).all() or not np.isfinite(p).all():
        raise ValueError('Expected aligned finite scores')
    return float(np.mean(np.abs(y-p)))


def line(x, y):
    x,y = (np.asarray(a,dtype=float) for a in (x,y))
    mae(y,x)
    z = x-x.mean()
    ss = float(z@z)
    if ss==0 or len(x)<2:
        raise ValueError('Expected variable training feature')
    b = float((z@(y-y.mean()))/ss)
    return float(y.mean()-b*x.mean()),b


def classification(y, scores, boundary):
    mae(y,scores)
    if not math.isfinite(boundary):
        raise ValueError('Invalid boundary')
    truth = np.asarray(y)<boundary
    alarm = np.asarray(scores)<boundary
    tp,fn,fp,tn = (int(a.sum()) for a in (truth&alarm,truth&~alarm,~truth&alarm,~truth&~alarm))
    return dict(tp=tp,fn=fn,fp=fp,tn=tn,accuracy=(tp+tn)/len(truth),
                recall=tp/(tp+fn) if tp+fn else None)


def run(data,out):
    used = check_features(['intake_index'])
    rows = load(data)
    first_eval = 26
    train, test = split(rows,first_eval)
    x,y = ([r[i] for r in train] for i in (2,3))
    z,t = ([r[i] for r in test] for i in (2,3))
    baseline = float(np.median(y))
    a,b = line(x,y)
    pred = [a+b*v for v in z]
    bd = 70
    report = dict(synthetic=True, features=used, lead_days=1, evaluation_starts_day=first_eval,
                  training_rows=len(train), evaluation_rows=len(test), gap_rows=len(rows)-len(train)-len(test),
                  baseline_median=baseline, intercept=a,slope=b,
                  mae=dict(baseline=mae(t,[baseline]*len(t)),linear=mae(t,pred)),
                  illustrative_mae_goal=3, low_score_boundary=bd,
                  classification=dict(always_no_alarm=classification(t,[bd]*len(t),bd),
                                      thresholded_linear=classification(t,pred,bd)))
    out = Path(out)
    out.mkdir(parents=True,exist_ok=True)
    (out/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='ascii')
    with (out/'predictions.csv').open('w',encoding='ascii',newline='') as f:
        w = csv.writer(f)
        w.writerow(['batch','day','actual','baseline','linear','error_actual_minus_linear'])
        for r, p in zip(test,pred): w.writerow([r[0],r[1],r[3],baseline,p,r[3]-p])
    from matplotlib.figure import Figure
    fig = Figure(figsize=(7.5,3.1),layout='constrained')
    ax = fig.subplots()
    days = [r[1] for r in test]
    ax.plot(days,t,'o-',label='Observed')
    ax.plot(days,pred,'s--',label='Linear model')
    ax.axhline(baseline,ls=':',color='0.35',label='Training median')
    ax.set(xlabel='Evaluation day',ylabel='Score',title='Synthetic future-window evaluation')
    ax.legend(ncol=3,fontsize=8)
    fig.savefig(out/'preview.png',dpi=140)
    return report
