"""Simulate sampling distributions and assess Student interval coverage."""
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import t

MU, SIGMA = 10.0, 4.0
MODELS = ('normal', 'shifted_exponential')
FIELDS = ('model', 'n', 'reps', 'level')


@dataclass(frozen=True)
class Scenario:
    model: str
    n: int
    reps: int
    level: float

    def __post_init__(self):
        if self.model not in MODELS:
            raise ValueError('Unknown population model')
        if type(self.n) is not int or not 2 <= self.n <= 256:
            raise ValueError('Sample size must be an integer from 2 to 256')
        if type(self.reps) is not int or not 2 <= self.reps <= 20000:
            raise ValueError('Repetitions must be an integer from 2 to 20000')
        check_level(self.level)


def check_level(level):
    if isinstance(level, bool) or not 0 < level < 1:
        raise ValueError('Confidence level must be between zero and one')


def load(path):
    with Path(path).open(encoding='ascii', newline='') as handle:
        rows = csv.reader(handle, strict=True)
        if next(rows, None) != list(FIELDS):
            raise ValueError('Invalid scenario header')
        result = []
        for row in rows:
            if len(row) != 4:
                raise ValueError('Expected four scenario fields')
            result.append(Scenario(row[0], int(row[1]), int(row[2]), float(row[3])))
    keys = {(s.model, s.n) for s in result}
    if not 1 <= len(result) <= 24 or len(keys) != len(result):
        raise ValueError('Need 1 to 24 unique model and size pairs')
    return sorted(result, key=lambda s: (s.model, s.n))


def t_interval(values, level=0.95):
    check_level(level)
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or x.size < 2 or not np.isfinite(x).all():
        raise ValueError('Need at least two finite values in one dimension')
    center = float(x.mean())
    se = float(x.std(ddof=1) / math.sqrt(x.size))
    half = float(t.isf((1-level)/2, x.size-1)) * se
    return center-half, center+half


def inspect(s, seed):
    tag = int.from_bytes(sha256(s.model.encode('ascii')).digest()[:4], 'little')
    rng = np.random.default_rng(np.random.SeedSequence([seed, tag, s.n]))
    shape = (s.reps, s.n)
    if s.model == 'normal':
        samples = rng.normal(MU, SIGMA, size=shape)
    else:
        samples = MU-SIGMA + rng.exponential(SIGMA, size=shape)
    means = samples.mean(axis=1)
    ses = samples.std(ddof=1, axis=1) / math.sqrt(s.n)
    half = t.isf((1-s.level)/2, s.n-1) * ses
    hits = int(np.count_nonzero((means-half <= MU) & (MU <= means+half)))
    p = hits/s.reps
    empirical = float(means.std(ddof=1))
    row = dict(model=s.model, n=s.n, reps=s.reps, level=s.level,
               mean_of_means=float(means.mean()), empirical_se=empirical,
               theoretical_se=SIGMA/math.sqrt(s.n), mean_estimated_se=float(ses.mean()),
               covered=hits, coverage=p, coverage_mc_se=math.sqrt(p*(1-p)/s.reps),
               mean_interval_width=float((2*half).mean()))
    return row, means


def exact_toy():
    return [sum(pair)/2 for pair in product((2, 4, 6), repeat=2)]


def run(source, output, seed=31):
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError('Seed must be an integer from 0 to 4294967295')
    result = [inspect(s, seed) for s in load(source)]
    rows = [row for row, _ in result]
    report = dict(scope='Synthetic IID draws; not operational evidence', seed=seed,
                  true_mean=MU, population_sd=SIGMA, scenarios=rows)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    (output/'report.json').write_text(json.dumps(report, indent=2)+'\n', encoding='ascii')
    with (output/'scenario-comparison.csv').open('w', encoding='ascii', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=tuple(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    fig = Figure(figsize=(8.6, 3.3), layout='constrained')
    FigureCanvasAgg(fig)
    ax, bx = fig.subplots(1, 2)
    for model, color in zip(MODELS, ['#176784', '#a85112']):
        subset = [(row, means) for row, means in result if row['model'] == model]
        if not subset:
            continue
        row, means = subset[0]
        name = model.replace('_', ' ')
        ax.hist(means, bins=35, histtype='step', density=True, linewidth=1.5,
                label=f"{name} (n={row['n']})", color=color)
        bx.plot([r['n'] for r, _ in subset], [r['coverage'] for r, _ in subset],
                'o-', color=color, label=name)
        bx.plot([r['n'] for r, _ in subset], [r['level'] for r, _ in subset],
                '--', color=color, alpha=.5)
    ax.axvline(MU, color='#444444', linestyle=':')
    ax.set(xlabel='Sample mean', ylabel='Density', title='Sampling distributions')
    bx.set(xlabel='Sample size', ylabel='Fraction covering true mean',
           title='Student intervals (dashed: nominal)')
    for plot in (ax, bx):
        plot.legend(fontsize=7)
        plot.grid(alpha=.2)
    fig.savefig(output/'preview.png', dpi=135)
    return report
