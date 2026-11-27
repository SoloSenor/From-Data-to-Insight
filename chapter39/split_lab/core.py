"""Synthetic split audit: rows, batches, and forward time."""
import csv
import json
from collections import defaultdict
from pathlib import Path
from random import Random
from statistics import mean, median
from math import isfinite
import numpy as np

HEADER = ['batch','day','repeat','intake_index','score']


def load(path):
    seen = set()
    batches = {}
    rows = []
    with Path(path).open(encoding='ascii', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != HEADER:
            raise ValueError('Unexpected columns')
        for r in reader:
            if set(r) != set(HEADER) or None in r.values():
                raise ValueError('Invalid row width')
            b,d,i,x,y = [r[k] for k in HEADER]
            d,i,x,y = int(d),int(i),float(x),float(y)
            if (not b.strip() or b.strip()!=b or d<1 or i<1 or
                    (b,i) in seen or not all(map(isfinite,(x,y))) or
                    batches.setdefault(b,(d,x)) != (d,x)):
                raise ValueError('Invalid or inconsistent observation')
            seen.add((b,i))
            rows.append((b,d,i,x,y))
    return sorted(rows,key=lambda r:(r[1],r[0],r[2]))


def audit(train, evaluation):
    a,b = {r[0] for r in train},{r[0] for r in evaluation}
    return {'train_rows':len(train), 'eval_rows':len(evaluation),
            'train_batches':len(a), 'eval_batches':len(b),
            'shared_batches':len(a & b),
            'eval_rows_seen_batch':sum(r[0] in a for r in evaluation)}


def partition(rows, mode, seed=39):
    if mode not in ('row','group'):
        raise ValueError('Unknown split mode')
    rows = sorted(rows,key=lambda r:(r[1],r[0],r[2]))
    units = list(range(len(rows))) if mode=='row' else sorted({r[0] for r in rows})
    if len(units)<2:
        raise ValueError('Need at least two split units')
    Random(seed).shuffle(units)
    held = set(units[:max(1,len(units)//4)])
    a,b = [],[]
    for i,row in enumerate(rows):
        key = i if mode=='row' else row[0]
        (b if key in held else a).append(row)
    return a,b


def forward(rows, validation_day=21, test_day=29):
    if validation_day>=test_day:
        raise ValueError('Evaluation boundaries must increase')
    if any(len(days)>1 for days in _batch_days(rows).values()):
        raise ValueError('Batch crosses day boundaries')
    a = [r for r in rows if r[1]<validation_day]
    b = [r for r in rows if validation_day<=r[1]<test_day]
    c = [r for r in rows if r[1]>=test_day]
    if not all((a,b,c)):
        raise ValueError('Empty forward partition')
    return a,b,c


def _batch_days(rows):
    groups = defaultdict(set)
    for b,d,*_ in rows:
        groups[b].add(d)
    return groups


def mae(y,p):
    if len(y)!=len(p) or len(y)==0 or not all(map(isfinite,(*y,*p))):
        raise ValueError('Expected aligned finite scores')
    return mean(abs(a-b) for a,b in zip(y,p))


def memory_predictions(train, evaluation):
    """Diagnostic only: memorizes known batches; impractical for new batches."""
    by = defaultdict(list)
    for b,_,_,_,y in train:
        by[b].append(y)
    table = {k:mean(v) for k,v in by.items()}
    fallback = median([r[4] for r in train])
    return [table.get(r[0],fallback) for r in evaluation]


def fit(train):
    y = [r[4] for r in train]
    matrix = np.array([[1,r[3]] for r in train], dtype=float)
    beta,_,rank,_ = np.linalg.lstsq(matrix,y,rcond=None)
    if rank!=2:
        raise ValueError('Need variable intake_index')
    return median(y),float(beta[0]),float(beta[1])


def score(model, rows):
    base,a,b = model
    observed = [r[4] for r in rows]
    pred = [a+b*r[3] for r in rows]
    return {'baseline_mae':mae(observed,[base]*len(rows)),
            'linear_mae':mae(observed,pred)},pred


def run(path, out):
    rows = load(path)
    out = Path(out)
    out.mkdir(parents=True,exist_ok=True)
    tr,val,te = forward(rows)
    historical = tr + val
    report = {'synthetic':True,'seed':39,'diagnostic_splits':{}}
    for name in ('row','group'):
        dtrain,ev = partition(historical,name)
        obs = [r[4] for r in ev]
        report['diagnostic_splits'][name] = {
            **audit(dtrain,ev),'batch_memory_mae':mae(obs,memory_predictions(dtrain,ev)),
            **score(fit(dtrain),ev)[0]}
    model = fit(tr)
    val_score,_ = score(model,val)
    locked = 'linear' if val_score['linear_mae']<val_score['baseline_mae'] else 'baseline'
    base,a,b = model
    pred = [a+b*r[3] if locked=='linear' else base for r in te]
    obs = [r[4] for r in te]
    report['forward'] = dict(validation_start=21,test_start=29,
        train=audit(tr,val), validation=val_score, locked_model=locked,
        refit_after_validation=False, test=audit(tr,te),
        test_mae=mae(obs,pred),test_reference_baseline_mae=mae(obs,[base]*len(te)),
        test_mean_signed_error=mean(q-p for q,p in zip(obs,pred)))
    (out/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='ascii')
    with (out/'test-predictions.csv').open('w',encoding='ascii',newline='') as f:
        w = csv.writer(f)
        w.writerow(['batch','day','repeat','score','prediction','actual_minus_prediction'])
        for (k,d,i,_,y),p in zip(te,pred): w.writerow([k,d,i,y,p,y-p])
    from matplotlib.figure import Figure
    fig = Figure(figsize=(7.5,3.2),layout='constrained')
    ax = fig.subplots()
    buckets = {}
    for k,d,*_ in te:
        buckets[k] = d
    for j,(k,d) in enumerate(buckets.items()):
        ii = [i for i,r in enumerate(te) if r[0]==k]
        ax.scatter([d]*len(ii),[obs[i] for i in ii],color='#12798a',label='Observed repeats' if j==0 else None)
        ax.scatter(d,pred[ii[0]],marker='x',color='#ca681b',label='Locked prediction' if j==0 else None)
    ax.axhline(base,color='0.4',ls=':',label='Training median')
    ax.set(xlabel='Test day',ylabel='Synthetic score',title='Forward test: new batches')
    ax.legend(fontsize=8,ncol=3)
    fig.savefig(out/'preview.png',dpi=140)
    return report
