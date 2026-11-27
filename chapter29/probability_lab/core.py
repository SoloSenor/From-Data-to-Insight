"""Conditional probabilities and a synthetic model comparison."""
import csv
import json
import math
from pathlib import Path

from scipy.stats import binom


def prob(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not 0 <= x <= 1:
        raise ValueError('Probability must be a finite number in [0, 1]')
    return float(x)


def ratio(n, d):
    if type(n) is not int or type(d) is not int or not 0 <= n <= d or d == 0:
        raise ValueError('Expected integer counts with 0 <= numerator <= denominator and denominator > 0')
    return n / d


def bayes(prior, sensitivity, false_positive_rate):
    prior, sensitivity, false_positive_rate = map(prob, (prior, sensitivity, false_positive_rate))
    # Normalize positive terms in log space to avoid underflow in both products.
    terms = [(prior, sensitivity), (1-prior, false_positive_rate)]
    logs = [math.log(a) + math.log(b) if a and b else -math.inf for a, b in terms]
    top = max(logs)
    if top == -math.inf:
        raise ValueError('Cannot condition on a zero-probability alert')
    true_weight, false_weight = [math.exp(x-top) for x in logs]
    return true_weight / (true_weight + false_weight)


def read_rows(path, header):
    with Path(path).open(encoding='ascii', newline='') as f:
        rows = csv.reader(f)
        if next(rows, None) != header:
            raise ValueError('Invalid CSV header')
        for row in rows:
            if len(row) != len(header) or not row[-1].isascii() or not row[-1].isdigit():
                raise ValueError('Invalid CSV row or count')
            yield (*row[:-1], int(row[-1]))


def read_alerts(path):
    required = {(s, a) for s in ('present', 'absent') for a in ('yes', 'no')}
    cells = {}
    for status, alert, count in read_rows(path, ['status', 'alert', 'count']):
        key = (status, alert)
        if key not in required or key in cells:
            raise ValueError('Unknown or duplicate alert cell')
        cells[key] = count
    if cells.keys() != required:
        raise ValueError('Missing alert cell')
    return cells


def read_groups(path, n=10):
    hist = {}
    for k, count in read_rows(path, ['alerts', 'groups']):
        if not k.isascii() or not k.isdigit() or not 0 <= int(k) <= n or int(k) in hist:
            raise ValueError('Invalid or duplicate group category')
        hist[int(k)] = count
    if hist.keys() != set(range(n+1)) or not sum(hist.values()):
        raise ValueError('Expected all categories and at least one group')
    return hist


def compare(data, out):
    data, out = Path(data), Path(out)
    cells = read_alerts(data/'alerts.csv')
    tp, fn, fp, tn = (cells[k] for k in [('present', 'yes'), ('present', 'no'),
                                          ('absent', 'yes'), ('absent', 'no')])
    total = tp + fn + fp + tn
    baseline = dict(total=total, true_alert=tp, missed=fn, false_alert=fp, true_no_alert=tn,
                    prior=ratio(tp+fn, total), sensitivity=ratio(tp, tp+fn),
                    false_positive_rate=ratio(fp, fp+tn), alert_probability=ratio(tp+fp, total),
                    joint_probability=ratio(tp, total), posterior=ratio(tp, tp+fp))
    sens, fpr = baseline['sensitivity'], baseline['false_positive_rate']
    priors = sorted({baseline['prior'], 0.10, 0.30})
    sensitivity = [dict(prior=p, alert_probability=sens*p+fpr*(1-p),
                        posterior=bayes(p, sens, fpr)) for p in priors]
    n = 10
    hist = read_groups(data/'group-histogram.csv', n)
    m = sum(hist.values())
    q = baseline['alert_probability']
    rows = [dict(alerts=k, groups=hist[k], observed_share=hist[k]/m,
                 model_mass=float(binom.pmf(k, n, q))) for k in range(n+1)]
    result = dict(scope='two synthetic inputs; not a fit test or industrial validation',
                  baseline=baseline, prior_sensitivity=sensitivity,
                  groups=m, trials_per_group=n, model='Binomial with independent trials and fixed p',
                  model_p=q, histogram=rows)
    out.mkdir(parents=True, exist_ok=True)
    (out/'report.json').write_text(json.dumps(result, indent=2)+'\n', encoding='ascii')
    with (out/'group-comparison.csv').open('w', encoding='ascii', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    plot(out/'preview.png', rows, m, n, q)
    return result


def plot(path, rows, m, n, q):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    import numpy as np

    x = np.array([r['alerts'] for r in rows])
    fig = Figure(figsize=(7.6, 3.6), layout='constrained')
    FigureCanvasAgg(fig)
    ax = fig.subplots()
    ax.bar(x-.2, [r['observed_share'] for r in rows], width=.4, label=f'Synthetic: {m} groups')
    ax.bar(x+.2, [r['model_mass'] for r in rows], width=.4,
           label=f'Binomial(n={n}, p={q:.3f})')
    ax.set(title='Alert counts: empirical share vs model mass', xlabel='Alerts per group',
           ylabel='Share or probability', xticks=x)
    ax.grid(axis='y', alpha=.2)
    ax.legend()
    fig.savefig(path, dpi=135)
