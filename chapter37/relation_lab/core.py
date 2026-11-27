"""Descriptive least-squares analysis of synthetic batches."""
import csv
import json
from pathlib import Path
import numpy as np
from scipy.stats import rankdata

FIELDS = ['batch', 'line', 'setting', 'score']


def correlation(x, y, method='pearson'):
    a, b = (np.asarray(v, dtype=float) for v in (x,y))
    if (a.ndim != 1 or a.shape != b.shape or a.size < 2 or
            not np.isfinite(a).all() or not np.isfinite(b).all()):
        raise ValueError('Expected aligned finite vectors')
    if method == 'spearman':
        a,b = rankdata(a),rankdata(b)
    elif method != 'pearson':
        raise ValueError('Unknown correlation method')
    a,b = a-a.mean(),b-b.mean()
    norms = np.linalg.norm(a)*np.linalg.norm(b)
    if norms == 0:
        raise ValueError('Correlation is undefined for a constant')
    return float(np.clip(a@b/norms,-1,1))


def fit(x, y):
    """Fit an explicit design matrix; include a constant column if intended."""
    x,y = np.asarray(x,dtype=float),np.asarray(y,dtype=float)
    if (x.ndim != 2 or y.ndim != 1 or len(y) != len(x) or not 0 < x.shape[1] < len(y)
            or not np.isfinite(x).all() or not np.isfinite(y).all()):
        raise ValueError('Expected finite design with residual degrees of freedom')
    beta,_,rank,_ = np.linalg.lstsq(x,y,rcond=None)
    if rank != x.shape[1]:
        raise ValueError('Rank-deficient design')
    fitted = x@beta
    residual = y-fitted
    sse = float(residual@residual)
    q,_ = np.linalg.qr(x,mode='reduced')
    hat = np.clip((q*q).sum(axis=1),0,1)
    mse = sse/(len(y)-len(beta))
    y2 = float(y@y)
    floor = (10*np.finfo(float).eps)**2*max(1.,y2)
    cook = [float(e*e*h/(len(beta)*mse*(1-h)**2))
            if sse > floor and 1-h > 1e-12 else None
            for e,h in zip(residual,hat)]
    return dict(beta=beta,fitted=fitted,residual=residual,sse=sse,hat=hat,cook=cook)


def vif(x):
    """VIF for predictors only; the auxiliary regression includes a constant."""
    x = np.asarray(x,dtype=float)
    if (x.ndim != 2 or not 0 < x.shape[1] < len(x) or not np.isfinite(x).all()):
        raise ValueError('Expected finite predictor matrix')
    z = x-x.mean(axis=0)
    result = []
    for i,y in enumerate(z.T):
        tss = float(y@y)
        if tss == 0:
            raise ValueError('VIF undefined for constant predictor')
        other = np.delete(z,i,axis=1)
        b = np.linalg.lstsq(other,y,rcond=None)[0]
        e = y-other@b
        ratio = float(e@e)/tss
        result.append(float('inf') if ratio <= 1e-14 else 1/ratio)
    return result


def load(path):
    rows = []
    ids = set()
    with Path(path).open(encoding='ascii',newline='') as f:
        r = csv.DictReader(f)
        if r.fieldnames != FIELDS:
            raise ValueError('Invalid CSV headers')
        for row in r:
            if set(row) != set(FIELDS) or None in row.values():
                raise ValueError('Invalid CSV row width')
            key,g,x,y = (row[k] for k in FIELDS)
            if not key.strip() or key != key.strip() or key in ids or g not in ('A','B'):
                raise ValueError('Invalid or duplicate batch or line')
            x,y = float(x),float(y)
            if not np.isfinite([x,y]).all():
                raise ValueError('Nonfinite numeric value')
            rows.append((key,g,x,y))
            ids.add(key)
    if any(sum(r[1]==g for r in rows)<3 for g in ('A','B')):
        raise ValueError('Each line needs at least three batches')
    return sorted(rows)


def run(path, out):
    rows = load(path)
    x = np.array([r[2] for r in rows])
    y = np.array([r[3] for r in rows])
    line = np.array([r[1] for r in rows])
    b = (line=='B').astype(float)
    center = x.mean()
    xc = x-center
    simple = np.column_stack([np.ones(len(x)),xc])
    multi = np.column_stack([simple,b])
    pooled, adjusted = fit(simple,y),fit(multi,y)
    groups = {}
    for g in ('A','B'):
        take = line==g
        groups[g] = dict(n=int(take.sum()),pearson=correlation(x[take],y[take]),
                         spearman=correlation(x[take],y[take],'spearman'),
                         slope=float(fit(simple[take],y[take])['beta'][1]))
    overlap = [float(max(x[line==g].min() for g in ('A','B'))),
               float(min(x[line==g].max() for g in ('A','B')))]
    report = dict(synthetic=True,n=len(rows),setting_center=float(center),
                  observed_overlap=overlap if overlap[0]<=overlap[1] else None,
                  pearson=correlation(x,y),spearman=correlation(x,y,'spearman'),
                  groups=groups,pooled_beta=pooled['beta'].tolist(),
                  adjusted_columns=['intercept_at_center_A','setting_centered','line_B'],
                  adjusted_beta=adjusted['beta'].tolist(),
                  sse=dict(pooled=pooled['sse'],adjusted=adjusted['sse']),
                  vif=vif(multi[:,1:]),interpretation='Descriptive association, not causation')
    out = Path(out)
    out.mkdir(parents=True,exist_ok=True)
    (out/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='ascii')
    with (out/'diagnostics.csv').open('w',encoding='ascii',newline='') as f:
        w = csv.writer(f)
        w.writerow(['batch','line','setting','score','fitted','residual','leverage','cook'])
        for r,p,e,h,d in zip(rows,adjusted['fitted'],adjusted['residual'],adjusted['hat'],adjusted['cook']):
            w.writerow([*r,float(p),float(e),float(h),d])
    from matplotlib.figure import Figure
    fig = Figure(figsize=(8,3.2),layout='constrained')
    a1,a2 = fig.subplots(1,2)
    for g,color in [('A','#23669a'),('B','#a64623')]:
        m = line==g
        gx = np.sort(x[m])
        a1.scatter(x[m],y[m],label=f'Line {g}',color=color)
        pa,ps,pb = adjusted['beta']
        a1.plot(gx,pa+ps*(gx-center)+pb*(g=='B'),color=color)
        a2.scatter(adjusted['fitted'][m],adjusted['residual'][m],color=color)
    a1.plot(np.sort(x),pooled['beta'][0]+pooled['beta'][1]*(np.sort(x)-center),
            '--',color='0.25',label='Pooled fit')
    a1.set(xlabel='Setting',ylabel='Score',title='Synthetic batches')
    a1.legend(fontsize=8)
    a2.axhline(0,color='0.35',lw=1)
    a2.set(xlabel='Fitted score',ylabel='Residual',title='Adjusted fit')
    fig.savefig(out/'preview.png',dpi=140)
    return report
