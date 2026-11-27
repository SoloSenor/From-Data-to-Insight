import csv
from hashlib import sha256
from io import StringIO
import json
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


def paired_summary(x):
    rows = []
    for shift in ['all', *SHIFTS]:
        g = x if shift == 'all' else x.loc[x['shift'].eq(shift)]
        g = g[['moisture_pct', 'strength_n']].dropna()
        has_variation = len(g) >= 3 and g.nunique().min() >= 2
        rows.append({'shift': shift, 'complete_pairs': len(g),
                     'pearson_r': g['moisture_pct'].corr(g['strength_n'])
                     if has_variation else None})
    return pd.DataFrame(rows)


def claim_log(period, shift):
    means = period.set_index('period')['mean_n']
    delta = means['current'] - means['baseline']
    wide = shift.pivot(index='shift', columns='period', values='mean_n')
    deltas = wide['current'] - wide['baseline']
    overall_status = ('not_evaluable' if pd.isna(delta) else
                      'observed_change' if delta != 0 else 'no_observed_change')
    if pd.isna(delta) or delta == 0 or deltas.isna().any():
        shift_status = 'not_evaluable'
    else:
        shift_status = ('same_direction' if (deltas * delta > 0).all()
                        else 'not_supported')
    return [
        {'id': 'Q01', 'question': 'Did overall measured mean strength change?',
         'result_ref': 'period-summary.csv', 'status': overall_status,
         'limit': 'Means use measured batches only.'},
        {'id': 'Q02', 'question': 'Does the same direction appear within each shift?',
         'result_ref': 'shift-summary.csv', 'status': shift_status,
         'limit': 'Inspect cell counts, coverage and measured shift shares.'},
        {'id': 'Q03', 'question': 'How does moisture co-vary with strength?',
         'result_ref': 'pairs.csv; moisture-strength.png', 'status': 'descriptive_only',
         'limit': 'Complete pairs only; pooled association is not a causal effect.'},
        {'id': 'Q04', 'question': 'What produced the apparent overall change?',
         'result_ref': None, 'status': 'unresolved',
         'limit': 'Check measurement coverage and compare independent comparable batches.'},
    ]


def render_plot(x, target):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    f = Figure(figsize=(6.4, 4), dpi=140, layout='constrained')
    FigureCanvasAgg(f)
    a = f.subplots()
    styles = {'day': ('#205c96', 'o'), 'night': ('#a54415', '^')}
    for name in SHIFTS:
        g = x.loc[x['shift'].eq(name), ['moisture_pct', 'strength_n']].dropna()
        color, marker = styles[name]
        a.scatter(g['moisture_pct'], g['strength_n'], c=color, marker=marker,
                  label=f'{name} (n={len(g)})', alpha=0.8)
    a.set(title='Moisture and strength: complete pairs',
          xlabel='Moisture (%)', ylabel='Strength (N)')
    a.grid(alpha=0.2)
    a.legend()
    f.savefig(target, format='png', dpi=140)


def build(data, out):
    raw = (Path(data) / 'pellets.csv').read_bytes()
    x = parse_data(raw)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    period = summarize(x, ['period'])
    shift = summarize(x, ['period', 'shift'])
    for name, frame in [('period-summary', period), ('shift-summary', shift),
                        ('pairs', paired_summary(x))]:
        frame.to_csv(out / (name + '.csv'), index=False, na_rep='',
                     float_format='%.6f', lineterminator='\n')
    render_plot(x, out / 'moisture-strength.png')
    audit = {'synthetic_data': True, 'unit_of_analysis': 'batch',
             'input_sha256': sha256(raw).hexdigest(), 'rows': len(x),
             'measured_strength': int(x['strength_n'].count()),
             'missing_strength': int(x['strength_n'].isna().sum()),
             'missing_moisture': int(x['moisture_pct'].isna().sum()),
             'questions': claim_log(period, shift)}
    (out / 'eda-log.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='ascii')
    return audit
