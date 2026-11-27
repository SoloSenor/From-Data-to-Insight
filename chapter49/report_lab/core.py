"""Make descriptive comparisons with explicit denominators and weights."""
import csv
from math import sqrt
from pathlib import Path

import numpy as np

PERIODS = ('before', 'after')
GROUPS = ('A', 'B')
HEADER = ['period', 'group', 'checks', 'rechecks']


def load(path):
    keys = {(p, g) for p in PERIODS for g in GROUPS}
    with Path(path).open(newline='', encoding='ascii') as file:
        reader = csv.reader(file)
        if next(reader, []) != HEADER:
            raise ValueError('Unexpected CSV schema')
        data = {}
        for p, g, n, x in reader:
            key = p, g
            if key not in keys or key in data:
                raise ValueError('Unexpected or duplicate cell')
            n, x = int(n), int(x)
            if n <= 0 or not 0 <= x <= n:
                raise ValueError('Invalid counts')
            data[key] = (n, x)
    if set(data) != keys:
        raise ValueError('Missing cell')
    return data


def wilson(n, x, z=1.959963984540054):
    if n <= 0 or not 0 <= x <= n:
        raise ValueError('Invalid counts')
    p = x/n
    d = 1 + z*z/n
    c = (p + z*z/(2*n))/d
    h = z*sqrt((p*(1-p) + z*z/(4*n))/n)/d
    return [max(0, c-h), min(1, c+h)]


def study(data, repeats=20000, seed=48):
    if repeats < 1000:
        raise ValueError('Use at least 1000 draws')
    n = np.array([[data[p, g][0] for g in GROUPS] for p in PERIODS])
    x = np.array([[data[p, g][1] for g in GROUPS] for p in PERIODS])
    rates = x/n
    weights = n[0]/n[0].sum()
    crude = x.sum(axis=1)/n.sum(axis=1)
    fixed = rates @ weights
    rng = np.random.default_rng(seed)
    draws = rng.binomial(n, rates, size=(repeats, *n.shape))/n
    fixed_diff_draws = (draws[:, 1] - draws[:, 0]) @ weights
    raw_diff = float(crude[1]-crude[0])
    fixed_diff = float(fixed[1]-fixed[0])
    return dict(design='synthetic', periods=list(PERIODS), groups=list(GROUPS),
                cells=[dict(period=p, group=g, checks=int(n[i, j]), rechecks=int(x[i, j]),
                            rate=float(rates[i, j]), wilson_95=wilson(n[i, j], x[i, j]))
                       for i, p in enumerate(PERIODS) for j, g in enumerate(GROUPS)],
                baseline_weights=weights.tolist(), crude_rates=crude.tolist(),
                fixed_mix_rates=fixed.tolist(), crude_change_pp=100*raw_diff,
                fixed_mix_change_pp=100*fixed_diff,
                composition_pp=100*(raw_diff-fixed_diff),
                fixed_change_interval_pp=(100*np.quantile(fixed_diff_draws, [.025, .975])).tolist(),
                uncertainty=dict(method='independent cell binomial plug-in bootstrap',
                                 level=.95, weights_and_counts_fixed=True, repeats=repeats, seed=seed))
