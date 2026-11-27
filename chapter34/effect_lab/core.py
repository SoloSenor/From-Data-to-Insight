"""Analyze synthetic paired batch differences with a two-sided t interval."""
import csv
import json
import math
from pathlib import Path
import re
from statistics import mean, stdev

from scipy.stats import t


def paired_summary(differences, *, margin=1.0, alpha=.05):
    values = list(differences)
    if len(values) < 2 or not all(math.isfinite(v) for v in values):
        raise ValueError('Need at least two finite differences.')
    if not math.isfinite(margin) or margin <= 0 or not 0 < alpha < 1:
        raise ValueError('Need a positive finite margin and 0 < alpha < 1.')
    n = len(values)
    effect, sd = float(mean(values)), stdev(values)
    if not sd:
        raise ValueError('A t analysis needs nonzero sample variation.')
    se = sd / math.sqrt(n)
    if not math.isfinite(se) or se <= 0:
        raise ValueError('Invalid standard error.')
    df = n - 1
    statistic = effect / se
    p = float(2 * t.sf(abs(statistic), df))
    half = float(t.isf(alpha / 2, df) * se)
    low, high = effect - half, effect + half
    if not all(map(math.isfinite, (statistic, p, low, high))):
        raise ValueError('Non-finite t analysis result.')
    if low > margin:
        status = 'above_benefit_margin'
    elif high < -margin:
        status = 'below_harm_margin'
    elif low > -margin and high < margin:
        status = 'within_practical_band'
    else:
        status = 'practical_conclusion_uncertain'
    return dict(n=n, effect=effect, sd=sd, se=se, df=df, t=statistic, p=p,
                ci_low=low, ci_high=high, reject_zero=p < alpha,
                practical_status=status)


def load_pairs(path):
    groups = {}
    with Path(path).open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ['scenario', 'pair', 'reference', 'candidate']:
            raise ValueError('Unexpected CSV columns.')
        for row in reader:
            if None in row or any(v is None or not v.strip() for v in row.values()):
                raise ValueError('Incomplete or extra fields.')
            scenario = row['scenario'].strip()
            if not re.fullmatch(r'[A-Za-z0-9_]{1,32}', scenario):
                raise ValueError('Invalid scenario identifier.')
            g = groups.setdefault(scenario, {})
            pair = row['pair'].strip()
            if pair in g:
                raise ValueError('Duplicate pair within scenario.')
            ref, cand = (float(row[k]) for k in ('reference', 'candidate'))
            delta = cand - ref
            if not all(map(math.isfinite, (ref, cand, delta))):
                raise ValueError('Non-finite score or difference.')
            g[pair] = delta
    if not groups:
        raise ValueError('No paired observations.')
    return {k: [v[p] for p in sorted(v)] for k, v in sorted(groups.items())}


def run(input_path, output_dir, *, margin=1.0, alpha=.05):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    rows = [dict(scenario=k, **paired_summary(v, margin=margin, alpha=alpha))
            for k, v in load_pairs(input_path).items()]
    report = dict(synthetic=True, direction='candidate_minus_reference',
                  alpha=alpha, practical_margin=margin, scenarios=rows)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n',
                                   encoding='ascii')
    with (out/'comparison.csv').open('w', encoding='ascii', newline='') as f:
        writer = csv.DictWriter(f, rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    fig, ax = plt.subplots(figsize=(8, 3.5), layout='constrained')
    try:
        ax.axvspan(-margin, margin, color='#bcc8da', alpha=.4, label='Practical band')
        ax.axvline(0, color='#555555', linestyle=':')
        for i, row in enumerate(rows):
            estimate = row['effect']
            ax.errorbar(estimate, i, xerr=[[estimate-row['ci_low']],
                                           [row['ci_high']-estimate]],
                        color='#176383', fmt='o', capsize=4)
        ax.set_yticks(range(len(rows)), [r['scenario'] for r in rows])
        ax.invert_yaxis()
        ax.set_xlabel('Mean paired difference (candidate minus reference)')
        ax.set_title(f'Synthetic scenarios: {100*(1-alpha):g}% individual t intervals')
        ax.legend(loc='upper right')
        fig.savefig(out/'preview.png', dpi=130)
    finally:
        plt.close(fig)
    return report
