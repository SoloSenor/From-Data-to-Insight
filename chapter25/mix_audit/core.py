import csv
from hashlib import sha256
from io import StringIO
import json
from math import fsum, isclose, isfinite
from pathlib import Path

import pandas as pd


COLUMNS = ['batch_id', 'period', 'shift', 'moisture_pct', 'strength_n']
PERIODS = ['baseline', 'current']
SHIFTS = ['day', 'night']


def read_data(path):
    return parse_data(Path(path).read_bytes())


def parse_data(raw):
    with StringIO(raw.decode('ascii'), newline='') as f:
        rows = list(csv.reader(f, strict=True))
    if not rows or rows[0] != COLUMNS or len(rows) < 2 or any(
            len(row) != len(COLUMNS) for row in rows[1:]):
        raise ValueError('Expected a nonempty table with the documented schema')
    x = pd.DataFrame(rows[1:], columns=COLUMNS, dtype='string')
    if not x['batch_id'].str.fullmatch(r'[0-9]{3}').all() or not x['batch_id'].is_unique:
        raise ValueError('Batch IDs must be unique three-digit strings')
    for col, allowed in [('period', PERIODS), ('shift', SHIFTS)]:
        if not x[col].isin(allowed).all():
            raise ValueError(f'Invalid category in {col}')
    for col, lo, hi in [('moisture_pct', 0, 100), ('strength_n', 0, None)]:
        s = x[col]
        blank = s.eq('')
        n = pd.to_numeric(s.mask(blank), errors='coerce').astype('Float64')
        bad = (~blank & (n.isna() | n.isin([float('inf'), -float('inf')]))
               | n.lt(lo).fillna(False))
        if hi is not None:
            bad = bad | n.gt(hi).fillna(False)
        if bad.any():
            raise ValueError(f'Invalid numeric value in {col}')
        x[col] = n
    return x.sort_values('batch_id').reset_index(drop=True)


def summarize(x, keys):
    if keys == ['period']:
        grid = pd.Index(PERIODS, name='period')
    elif keys == ['period', 'shift']:
        grid = pd.MultiIndex.from_product([PERIODS, SHIFTS], names=keys)
    else:
        raise ValueError('Unsupported summary keys')
    values = x[[*keys, 'strength_n']].copy()
    s = values.groupby(keys)['strength_n'].agg(rows='size', measured='count',
                                         mean_n='mean', median_n='median')
    s = s.reindex(grid)
    for name in ('rows', 'measured'):
        s[name] = s[name].fillna(0).astype('int64')
    s['missing'] = s['rows'] - s['measured']
    s['coverage'] = s['measured'].div(s['rows'].where(s['rows'].ne(0)))
    return s.reset_index()


def measured_weights(cells, period):
    if period not in PERIODS:
        raise ValueError('Unknown period')
    counts = cells.loc[cells['period'].eq(period)].set_index('shift')['measured']
    total = int(counts.sum())
    if total == 0:
        raise ValueError('Reference period has no measured values')
    return {key: int(counts[key]) / total for key in SHIFTS}


def weighted_mean(cells, period, weights):
    if period not in PERIODS:
        raise ValueError('Unknown period')
    if set(weights) != set(SHIFTS):
        raise ValueError('Provide a weight for each shift')
    values = tuple(weights.values())
    if (any(isinstance(v, bool) or not isinstance(v, (int, float))
            or not isfinite(v) or not 0 <= v <= 1 for v in values)
            or not isclose(fsum(values), 1, rel_tol=0, abs_tol=1e-12)):
        raise ValueError('Weights must be finite, nonnegative and sum to one')
    records = cells.loc[cells['period'].eq(period)].set_index('shift')
    terms = []
    for shift in SHIFTS:
        if weights[shift] == 0:
            continue
        mean = records.at[shift, 'mean_n']
        if pd.isna(mean):
            raise ValueError(f'No measured value for positive weight: {period}/{shift}')
        if not isfinite(float(mean)):
            raise ValueError('Nonfinite cell mean')
        terms.append(weights[shift] * float(mean))
    return fsum(terms)


def compare(cells):
    own = {p: measured_weights(cells, p) for p in PERIODS}
    references = {
        'baseline_measured': own['baseline'],
        'equal_shift': dict.fromkeys(SHIFTS, 0.5),
        'current_measured': own['current'],
    }
    rows = []
    for label, weights in [('observed', None), *references.items()]:
        old, new = [weighted_mean(cells, p, own[p] if weights is None else weights)
                    for p in PERIODS]
        rows.append({'method': label, 'baseline_n': old, 'current_n': new,
                     'change_n': new - old})
    return rows, references


def decompose(cells):
    rows, _ = compare(cells)
    observed, fixed = rows[:2]
    within = fixed['change_n']
    composition = observed['current_n'] - fixed['current_n']
    return {'reference': 'baseline_measured', 'within_shift_n': within,
            'composition_at_current_means_n': composition,
            'observed_change_n': observed['change_n']}


def reversal(cells):
    by_period = cells.pivot(index='shift', columns='period', values='mean_n')
    changes = by_period['current'] - by_period['baseline']
    if changes.isna().any():
        return None
    observed = [weighted_mean(cells, p, measured_weights(cells, p)) for p in PERIODS]
    diff = observed[1] - observed[0]
    return bool((diff < 0 and changes.gt(0).all()) or (diff > 0 and changes.lt(0).all()))


def render_plot(cells, rows, target):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    fig = Figure(figsize=(7.2, 3.6), layout='constrained')
    FigureCanvasAgg(fig)
    left, right = fig.subplots(1, 2, sharey=True)
    for shift, marker in [('day', 'o'), ('night', '^')]:
        s = cells.loc[cells['shift'].eq(shift)].set_index('period').loc[PERIODS]
        left.plot([0, 1], s['mean_n'], marker=marker, label=shift)
        for i, row in enumerate(s.itertuples()):
            left.annotate(f'n={row.measured}', (i, row.mean_n),
                          xytext=(5, 5), textcoords='offset points', fontsize=8)
    for row, style, label in zip(rows, ['o-', 's--'], ['observed', 'baseline mix']):
        right.plot([0, 1], [row['baseline_n'], row['current_n']], style, label=label)
    left.set(title='Within shifts', ylabel='Mean measured strength (N)')
    right.set(title='Observed vs. fixed weights')
    for ax in (left, right):
        ax.set(xticks=[0, 1], xticklabels=PERIODS, xlim=(-0.15, 1.25))
        ax.grid(axis='y', alpha=.25)
        ax.legend(loc='center left', fontsize=8)
    fig.savefig(target, dpi=125)


def build(data, out):
    raw = (Path(data) / 'pellets.csv').read_bytes()
    x = parse_data(raw)
    cells = summarize(x, ['period', 'shift'])
    rows, weights = compare(cells)
    report = {'input_sha256': sha256(raw).hexdigest(),
              'reversal': reversal(cells), 'reference_weights': weights,
              'decomposition': decompose(cells),
              'limit': 'Descriptive synthetic data; not causal or for product release.'}
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    cells.to_csv(out / 'shift-summary.csv', index=False, float_format='%.8f', lineterminator='\n')
    pd.DataFrame(rows).to_csv(out / 'comparison.csv', index=False,
                              float_format='%.8f', lineterminator='\n')
    (out / 'quality.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n',
                                     encoding='ascii')
    render_plot(cells, rows, out / 'comparison.png')
    return report


