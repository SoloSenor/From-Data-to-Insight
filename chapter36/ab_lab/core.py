"""Fixed-horizon synthetic A/B report for independent eligible units."""
import csv
import json
import math
from pathlib import Path
from statistics import NormalDist
from scipy.stats import binomtest

FIELDS = ['unit', 'arm', 'start_day', 'converted', 'complaint']


def wilson(x, n, level=.95):
    if type(x) is not int or type(n) is not int or not 0 <= x <= n or n < 1:
        raise ValueError('Invalid binomial counts')
    if not 0 < level < 1:
        raise ValueError('Invalid confidence level')
    z = NormalDist().inv_cdf((1 + level) / 2)
    p = x / n
    d = 1 + z*z/n
    c = (p + z*z/(2*n))/d
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return max(0., c-h), min(1., c+h)


def risk_diff(a, n_a, b, n_b, level=.95):
    al, au = wilson(a, n_a, level)
    bl, bu = wilson(b, n_b, level)
    pa, pb = a/n_a, b/n_b
    d = pb-pa
    return d, max(-1., d-math.hypot(pb-bl, au-pa)), min(1., d+math.hypot(bu-pb, pa-al))


def n_per_arm(p0, p1, alpha=.05, power=.8):
    if not (0 < p0 < 1 and 0 < p1 < 1 and p0 != p1 and
            0 < alpha < 1 and .5 < power < 1):
        raise ValueError('Invalid planning inputs')
    q = (p0+p1)/2
    nd = NormalDist()
    a = nd.inv_cdf(1-alpha/2)*math.sqrt(2*q*(1-q))
    b = nd.inv_cdf(power)*math.sqrt(p0*(1-p0)+p1*(1-p1))
    return math.ceil(((a+b)/(p1-p0))**2)


def load_rows(path, last_day):
    rows = []
    seen = set()
    with Path(path).open(encoding='ascii', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError('Unexpected CSV fields')
        for r in reader:
            if set(r) != set(FIELDS) or None in r.values():
                raise ValueError('Invalid CSV row width')
            u, arm, day, conversion, harm = (r[k] for k in FIELDS)
            if not u.strip() or u != u.strip() or u in seen:
                raise ValueError('Missing or duplicate unit')
            if arm not in ('A', 'B') or conversion not in ('0','1') or harm not in ('0','1'):
                raise ValueError('Invalid arm or outcome')
            if not day.isdecimal() or not 1 <= int(day) <= last_day:
                raise ValueError('Start day out of window')
            seen.add(u)
            rows.append((arm, int(conversion), int(harm)))
    return rows


def decision(ready, srm_p, main_low, harm_high, cfg):
    if not ready or srm_p < cfg['srm_alpha']:
        return 'audit_or_wait'
    if main_low <= cfg['min_gain'] or harm_high > cfg['max_harm']:
        return 'hold'
    return 'review_rollout'


def load_plan(path):
    cfg = json.loads(Path(path).read_text(encoding='ascii'))
    ints = ['last_start_day', 'followup_days', 'snapshot_day', 'min_per_arm']
    nums = ['min_gain', 'max_harm', 'srm_alpha', 'value_per_conversion',
            'cost_per_complaint', 'cost_per_unit']
    if not isinstance(cfg, dict) or set(cfg) != set(ints + nums):
        raise ValueError('Unexpected plan fields')
    if any(type(cfg[k]) is not int or cfg[k] < 1 for k in ints):
        raise ValueError('Invalid planning integer')
    if any(type(cfg[k]) not in (int,float) or not math.isfinite(cfg[k]) or
           cfg[k] < 0 for k in nums):
        raise ValueError('Invalid planning number')
    if any(not 0 < cfg[k] < 1 for k in nums[:3]):
        raise ValueError('Invalid planning probability')
    return cfg


def run(data, plan, out_dir):
    cfg = load_plan(plan)
    if cfg['snapshot_day'] < cfg['last_start_day'] + cfg['followup_days']:
        raise ValueError('Snapshot is before follow-up completion')
    rows = load_rows(data, cfg['last_start_day'])
    counts = {k: [sum(r[0] == k for r in rows)] +
              [sum(r[i] for r in rows if r[0] == k) for i in (1,2)]
              for k in ('A','B')}
    (na, ca, ha), (nb, cb, hb) = counts.values()
    if not na or not nb:
        raise ValueError('Both groups are required')
    metrics = {}
    for name, a, b in [('conversion',ca,cb), ('complaint',ha,hb)]:
        d, lo, hi = risk_diff(a,na,b,nb)
        metrics[name] = dict(a=a/na,b=b/nb,diff=d,low=lo,high=hi)
    srm = float(binomtest(nb,na+nb,p=.5).pvalue)
    main, harm = metrics.values()
    flag = decision(min(na,nb) >= cfg['min_per_arm'], srm, main['low'], harm['high'], cfg)
    v, c, f = (cfg[k] for k in ('value_per_conversion','cost_per_complaint','cost_per_unit'))
    sensitivity = dict(point=v*main['diff']-c*harm['diff']-f,
                       lower_endpoint_scenario=v*main['low']-c*harm['high']-f,
                       upper_endpoint_scenario=v*main['high']-c*harm['low']-f)
    report = dict(synthetic=True, assignment='independent_bernoulli_0.5', counts=counts,
                  nominal_individual_ci=.95, detected_srm_p=srm, metrics=metrics,
                  plan=cfg, decision=flag, sensitivity_not_a_ci=sensitivity)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='ascii')
    with (out/'comparison.csv').open('w',encoding='ascii',newline='') as f:
        w = csv.DictWriter(f, fieldnames=['metric','a','b','diff','low','high'])
        w.writeheader()
        for name, m in metrics.items():
            w.writerow(dict(metric=name,**m))
    from matplotlib.figure import Figure
    fig = Figure(figsize=(7,2.6), layout='constrained')
    ax = fig.subplots()
    for y, (name, m) in enumerate(metrics.items()):
        ax.errorbar(100*m['diff'], y,
                    xerr=[[100*(m['diff']-m['low'])],[100*(m['high']-m['diff'])]],
                    fmt='o', color='#135486', capsize=4)
        target = cfg['min_gain' if y == 0 else 'max_harm']
        ax.plot(100*target,y,'D',color='#ac3919',label='Decision threshold' if y == 0 else None)
    ax.axvline(0, color='0.6', lw=1)
    ax.set_yticks([0,1],list(metrics))
    ax.invert_yaxis()
    ax.set_xlabel('B - A (percentage points); individual 95% intervals')
    ax.set_title('Synthetic A/B experiment')
    ax.legend(loc='lower right')
    fig.savefig(out/'preview.png',dpi=140)
    return report
