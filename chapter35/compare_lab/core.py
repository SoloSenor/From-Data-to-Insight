"""Teaching demonstrations chosen by design, not by the smallest p-value."""
import csv
import json
import math
from pathlib import Path
from statistics import mean, variance

from scipy import stats


def sample(values):
    if not isinstance(values, list) or len(values) < 2 or not all(
            type(v) in (int, float) and math.isfinite(v) for v in values):
        raise ValueError('Need at least two finite numeric values.')
    return values


def counts(table):
    if (not isinstance(table, list) or len(table) != 2
        or any(not isinstance(row, list) or len(row) != 2 for row in table)
        or any(type(v) is not int or v < 0 for row in table for v in row)
        or not all(sum(row) > 0 for row in table)
        or not all(sum(col) > 0 for col in zip(*table))):
        raise ValueError('Need a 2x2 table with nonnegative integers and positive margins.')
    return table


def holm(pvalues):
    """Return Holm-adjusted p-values in input order."""
    p = list(pvalues)
    if any(not 0 <= v <= 1 for v in p):
        raise ValueError('P-values must be in [0, 1].')
    out = [0.] * len(p)
    running = 0.
    for j, i in enumerate(sorted(range(len(p)), key=p.__getitem__)):
        running = max(running, min(1., (len(p)-j)*p[i]))
        out[i] = running
    return out


def analyze(spec):
    kind = spec.get('design')
    low = high = None
    if kind == 'independent_means':
        r, c = map(sample, (spec.get('reference'), spec.get('candidate')))
        if variance(r) + variance(c) <= 0:
            raise ValueError('Welch needs positive total estimated variance.')
        t = stats.ttest_ind(c, r, equal_var=False)
        ci = t.confidence_interval()
        low, high = ci.low, ci.high
        method, effect, scale, n = 'welch_t', mean(c)-mean(r), 'mean_difference', len(c)+len(r)
    elif kind == 'paired_means':
        pairs = spec.get('pairs')
        if not isinstance(pairs, dict) or len(pairs) < 2:
            raise ValueError('Need at least two keyed pairs.')
        d = []
        for key in sorted(pairs):
            row = sample(pairs[key])
            if len(row) != 2:
                raise ValueError('Each pair needs a reference and a candidate.')
            d.append(row[1]-row[0])
        sample(d)
        if variance(d) <= 0:
            raise ValueError('Paired t needs nonzero variance of differences.')
        t = stats.ttest_1samp(d, 0)
        ci = t.confidence_interval()
        low, high = ci.low, ci.high
        method, effect, scale, n = 'paired_t', mean(d), 'mean_difference', len(d)
    elif kind == 'binary_independent':
        (a,b),(c,d) = counts(spec.get('table'))
        t = stats.fisher_exact([[a,b],[c,d]], alternative='two-sided')
        method, effect, scale, n = 'fisher_exact', c/(c+d)-a/(a+b), 'risk_difference', a+b+c+d
    elif kind == 'independent_multiple_means':
        g = spec.get('groups')
        if not isinstance(g, dict) or len(g) < 3:
            raise ValueError('Need at least three groups.')
        groups = [sample(g[k]) for k in sorted(g)]
        if sum(map(variance, groups)) <= 0:
            raise ValueError('ANOVA needs nonzero within-group variation.')
        t = stats.f_oneway(*groups)
        all_values = [v for group in groups for v in group]
        grand = mean(all_values)
        between = sum(len(group)*(mean(group)-grand)**2 for group in groups)
        total = sum((v-grand)**2 for v in all_values)
        method, effect, scale, n = 'one_way_anova', between/total, 'eta_squared', len(all_values)
    else:
        raise ValueError('Unknown design.')
    if not math.isfinite(t.pvalue):
        raise ValueError('Nonfinite p-value.')
    # A Fisher exact odds ratio can be infinite when there is a zero cell.
    statistic = float(t.statistic) if math.isfinite(t.statistic) else None
    return dict(method=method, n=n, effect=float(effect), effect_scale=scale,
                statistic=statistic, p=float(t.pvalue),
                ci_low=None if low is None else float(low),
                ci_high=None if high is None else float(high))


def unique_object(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError('Duplicate JSON key.')
        result[key] = value
    return result


def run(input_path, output_dir):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    specs = json.loads(Path(input_path).read_text(encoding='utf-8'),
                       object_pairs_hook=unique_object)
    if (not isinstance(specs, dict) or not specs or
        any(not k.isascii() or not k.isidentifier() or len(k) > 32
            or not isinstance(s, dict) for k,s in specs.items())):
        raise ValueError('Need named scenario objects with short ASCII identifiers.')
    rows = [dict(scenario=k, **analyze(specs[k])) for k in sorted(specs)]
    for row, adjusted in zip(rows, holm(r['p'] for r in rows)):
        row['p_holm'] = adjusted
    report = dict(synthetic=True, family_alpha=.05, intervals='individual_95_percent',
                  one_test_per_scenario=True, scenarios=rows)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    text = json.dumps(report, indent=2, allow_nan=False)+'\n'
    (out/'report.json').write_text(text, encoding='ascii')
    with (out/'comparison.csv').open('w', encoding='ascii', newline='') as f:
        writer = csv.DictWriter(f, rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    fig, ax = plt.subplots(figsize=(8, 3.5), layout='constrained')
    try:
        for i,row in enumerate(rows):
            ax.plot([row['p'], row['p_holm']], [i,i], color='#8ca5b2')
        positions = list(range(len(rows)))
        ax.scatter([r['p'] for r in rows], positions, label='Raw', marker='o')
        ax.scatter([r['p_holm'] for r in rows], positions, label='Holm', marker='x')
        ax.axvline(.05, color='#777777', linestyle=':')
        ax.set_yticks(positions, [r['scenario'] for r in rows])
        ax.set_xlim(-.01, 1.01)
        ax.set_xlabel('p-value (linear scale)')
        ax.set_title('Synthetic comparisons: raw and adjusted p-values')
        ax.legend(loc='best')
        fig.savefig(out/'preview.png', dpi=130)
    finally:
        plt.close(fig)
    return report
