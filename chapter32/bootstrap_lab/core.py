"""Bootstrap means for IID units and balanced independent clusters."""
import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import t


def vector(values):
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or not 2 <= x.size <= 2000 or not np.isfinite(x).all():
        raise ValueError('Need 2 to 2000 finite values in one dimension')
    return x


def resample(values, reps=10000, seed=32, statistic='mean'):
    x = vector(values)
    if type(reps) is not int or not 2 <= reps <= 20000:
        raise ValueError('Repetitions must be an integer from 2 to 20000')
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError('Seed must be an integer from 0 to 4294967295')
    if statistic not in ('mean', 'median'):
        raise ValueError('Statistic must be mean or median')
    rng = np.random.default_rng(seed)
    aggregate = np.mean if statistic == 'mean' else np.median
    result = []
    for start in range(0, reps, 512):
        index = rng.integers(x.size, size=(min(512, reps-start), x.size))
        result.append(aggregate(x[index], axis=1))
    return np.concatenate(result)


def check_level(level):
    if isinstance(level, (bool, np.bool_)) or not 0 < level < 1:
        raise ValueError('Level must be a proportion strictly between zero and one')


def percentile(draws, level=.95):
    check_level(level)
    x = np.asarray(draws, dtype=float)
    if x.ndim != 1 or x.size < 2 or not np.isfinite(x).all():
        raise ValueError('Need at least two finite bootstrap draws')
    p = (1-level)/2
    return tuple(float(v) for v in np.quantile(x, [p, 1-p], method='linear'))


def student(values, level=.95):
    check_level(level)
    x = vector(values)
    center = float(x.mean())
    margin = float(t.isf((1-level)/2, x.size-1)*x.std(ddof=1)/math.sqrt(x.size))
    return center-margin, center+margin


def load(path):
    groups, units = {}, set()
    with Path(path).open(encoding='ascii', newline='') as handle:
        rows = csv.reader(handle, strict=True)
        if next(rows, None) != ['batch_id', 'reading_id', 'score']:
            raise ValueError('Invalid reading header')
        for row in rows:
            if len(row) != 3:
                raise ValueError('Expected three reading fields')
            batch, reading, raw = row
            score = float(raw)
            if not batch or not reading or reading in units or not math.isfinite(score):
                raise ValueError('Invalid or duplicate reading')
            units.add(reading)
            if len(units) > 2000:
                raise ValueError('Demo supports at most 2000 readings')
            groups.setdefault(batch, {})[reading] = score
    sizes = {len(g) for g in groups.values()}
    if len(groups) < 2 or len(sizes) != 1 or min(sizes) < 2:
        raise ValueError('Demo needs at least two equally sized batches with replication')
    return {key: [group[k] for k in sorted(group)] for key, group in sorted(groups.items())}


def run(source, output, reps=10000, seed=32):
    groups = load(source)
    x = np.asarray(list(groups.values()))
    batch_means = x.mean(axis=1)
    # Equal batch sizes make resampling the batch means equivalent to
    # resampling whole batches for this particular statistic.
    flat = x.ravel()
    row_draws = resample(flat, reps, seed)
    batch_draws = resample(batch_means, reps, seed)
    t_low, t_high = student(batch_means)
    methods = []
    for name, n, draws, low, high in (
        ('row_percentile_diagnostic', flat.size, row_draws, *percentile(row_draws)),
        ('batch_percentile', batch_means.size, batch_draws, *percentile(batch_draws)),
        ('batch_student', batch_means.size, None, t_low, t_high),
    ):
        se = (float(draws.std(ddof=1)) if draws is not None else
              float(batch_means.std(ddof=1)/math.sqrt(batch_means.size)))
        methods.append(dict(method=name, units=int(n), estimate=float(batch_means.mean()),
                            se=se, lower=low, upper=high, width=high-low))
    report = dict(scope='Synthetic balanced batches; row method is a diagnostic only',
                  seed=seed, reps=reps, nominal_level=.95, batches=x.shape[0],
                  readings_per_batch=x.shape[1], methods=methods)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    (output/'report.json').write_text(json.dumps(report, indent=2)+'\n', encoding='ascii')
    with (output/'interval-comparison.csv').open('w', encoding='ascii', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=tuple(methods[0]))
        writer.writeheader()
        writer.writerows(methods)
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    fig = Figure(figsize=(8.4, 3.4), layout='constrained')
    FigureCanvasAgg(fig)
    ax, bx = fig.subplots(1, 2)
    bins = np.linspace(min(row_draws.min(), batch_draws.min()),
                       max(row_draws.max(), batch_draws.max()), 35)
    if bins[0] == bins[-1]:
        bins = np.linspace(bins[0]-0.5, bins[-1]+0.5, 35)
    ax.hist(row_draws, bins=bins, density=True, histtype='step', label='Rows (diagnostic)')
    ax.hist(batch_draws, bins=bins, density=True, histtype='step', label='Batches')
    ax.legend(fontsize=8)
    ax.set(xlabel='Bootstrap mean', ylabel='Density', title='Resampling distributions')
    for i, (row, label) in enumerate(zip(methods, ('Row percentile*', 'Batch percentile', 'Batch t'))):
        bx.hlines(i, row['lower'], row['upper'], linewidth=2)
        bx.plot(row['estimate'], i, 'o', color='#185273')
    bx.set_yticks(range(3), ['Row percentile*', 'Batch percentile', 'Batch t'])
    bx.invert_yaxis()
    bx.set(xlabel='Mean score (*diagnostic only)', title='Nominal 95% intervals')
    for plot in (ax, bx):
        plot.grid(alpha=.2)
    fig.savefig(output/'preview.png', dpi=135)
    return report
