"""Descriptive time-series sensitivity audit for synthetic monthly data."""
import csv
import json
import math
import re
from pathlib import Path

import pandas as pd

METHOD_CHANGE = pd.Period('2024-07', freq='M')
SCENARIOS = {
    'h1_mean': ('01', '06', 'mean', False, False),
    'h1_median': ('01', '06', 'median', False, False),
    'h1_exclude_flag': ('01', '06', 'mean', True, False),
    'h1_paired_mean': ('01', '06', 'mean', False, True),
    'h1_paired_exclude_flag': ('01', '06', 'mean', True, True),
    'q1_mean': ('01', '03', 'mean', False, False),
    'q2_mean': ('04', '06', 'mean', False, False),
    'q2_median': ('04', '06', 'median', False, False),
    'full_mean': ('01', '12', 'mean', False, False),
}


def read_monthly(path):
    rows = {}
    with Path(path).open(encoding='ascii', newline='') as handle:
        reader = csv.DictReader(handle, strict=True)
        if reader.fieldnames != ['month', 'method', 'strength_n']:
            raise ValueError('Unexpected CSV columns.')
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError('Malformed CSV row.')
            if not re.fullmatch(r'202[34]-(0[1-9]|1[0-2])', row['month']):
                raise ValueError('Month must be YYYY-MM in 2023 or 2024.')
            month = pd.Period(row['month'], freq='M')
            if month in rows:
                raise ValueError(f'Duplicate month: {month}')
            method = row['method']
            if method != ('B' if month >= METHOD_CHANGE else 'A'):
                raise ValueError(f'Unexpected method for {month}.')
            raw = row['strength_n']
            value = float(raw) if raw else math.nan
            if raw and (not math.isfinite(value) or value < 0):
                raise ValueError('Strength must be finite and nonnegative.')
            rows[month] = (method, value, True)
    if not rows:
        raise ValueError('No monthly records.')
    index = pd.period_range('2023-01', '2024-12', freq='M', name='month')
    frame = pd.DataFrame([rows.get(m, ('', math.nan, False)) for m in index],
                         index=index, columns=['method', 'strength_n', 'recorded'])
    frame['flagged'] = frame['strength_n'].gt(400)
    return frame


def rolling_view(frame):
    strength = frame['strength_n']
    # Runs, not just method labels, prevent bridging a break or an absent row.
    runs = frame['method'].ne(frame['method'].shift()).cumsum()
    return pd.DataFrame({
        'observed_count_3m': strength.rolling(3, min_periods=1).count().astype(int),
        'observed_mean_3m': strength.rolling(3, min_periods=2).mean(),
        'strict_same_method_mean_3m': strength.groupby(runs).transform(
            lambda s: s.rolling(3, min_periods=3).mean()),
    })


def compare(frame, scenario):
    if scenario not in SCENARIOS:
        raise ValueError(f'Unknown scenario: {scenario}')
    start, end, reducer, exclude, paired = SCENARIOS[scenario]
    windows = [frame.loc[f'{y}-{start}':f'{y}-{end}'] for y in (2023, 2024)]
    usable = [w.loc[~w['flagged']] if exclude else w for w in windows]
    used = [w.loc[w['strength_n'].notna()] for w in usable]
    if paired:
        common = set(used[0].index.month) & set(used[1].index.month)
        used = [w.loc[w.index.month.isin(common)] for w in used]
    methods = [','.join(sorted(w['method'].unique())) for w in used]
    values = [float(getattr(w['strength_n'], reducer)()) if len(w) else None
              for w in used]
    comparable = methods[0] == methods[1] and methods[0] in {'A', 'B'}
    delta = None if None in values else values[1] - values[0]
    direction = ('unavailable' if delta is None else 'flat' if abs(delta) < 1e-9
                 else 'up' if delta > 0 else 'down')
    return dict(scenario=scenario, reducer=reducer, exclude_flag=exclude, paired=paired,
                expected_2023=len(windows[0]), expected_2024=len(windows[1]),
                recorded_2023=int(windows[0]['recorded'].sum()),
                recorded_2024=int(windows[1]['recorded'].sum()),
                used_2023=len(used[0]), used_2024=len(used[1]),
                methods_2023=methods[0], methods_2024=methods[1],
                same_single_method=comparable, value_2023=values[0],
                value_2024=values[1], delta_n=delta, direction=direction)


def findings(results):
    by_id = {r['scenario']: r for r in results}
    scope = ['h1_mean', 'h1_median', 'h1_exclude_flag', 'h1_paired_mean',
             'h1_paired_exclude_flag']
    directions = {by_id[k]['direction'] for k in scope}
    state = ('insufficient_data' if 'unavailable' in directions else
             'stable_within_scope' if len(directions) == 1 else 'sensitive')
    return dict(h1_direction_status=state, h1_scope=scope,
                observed_directions=sorted(directions),
                method_change=str(METHOD_CHANGE), full_year_method_comparable=bool(
                    by_id['full_mean']['same_single_method']),
                note='Descriptive only. Synthetic data. No causal or release claim.')


def write_csv(path, frame, index=False):
    frame.to_csv(path, index=index, encoding='ascii', lineterminator='\n',
                 float_format='%.6f', na_rep='')


def plot(frame, rolling, path):
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    fig = Figure(figsize=(9, 4.8), constrained_layout=True)
    FigureCanvasAgg(fig)
    ax = fig.subplots()
    times = frame.index.to_timestamp()
    ax.plot(times, frame['strength_n'], marker='o', color='#214863', label='Observed')
    ax.plot(times, rolling['strict_same_method_mean_3m'], color='#21866a',
            linestyle='--', label='3-month mean: complete, same method')
    flagged = frame['flagged']
    ax.scatter(times[flagged], frame.loc[flagged, 'strength_n'], color='#be5138',
               marker='D', zorder=3, label='Sensitivity flag (> 400 N)')
    ax.axvline(METHOD_CHANGE.to_timestamp(), color='#596370', linestyle=':',
               label='Method B starts')
    ax.set(title='Synthetic pellet strength: gaps, flag, and method change',
           xlabel='Calendar month', ylabel='Strength (N)')
    ax.grid(axis='y', alpha=.25)
    ax.legend(loc='upper left', fontsize=8)
    fig.savefig(path, dpi=145)


def build(data_dir, out_dir):
    frame = read_monthly(Path(data_dir) / 'monthly.csv')
    rolling = rolling_view(frame)
    results = [compare(frame, key) for key in SCENARIOS]
    log = findings(results)
    log['coverage'] = dict(expected=len(frame), recorded=int(frame['recorded'].sum()),
                           measured=int(frame['strength_n'].count()),
                           absent=int((~frame['recorded']).sum()),
                           blank=int((frame['recorded'] & frame['strength_n'].isna()).sum()))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / 'monthly-grid.csv', frame.join(rolling), index=True)
    write_csv(out / 'sensitivity.csv', pd.DataFrame(results))
    (out / 'findings.json').write_text(json.dumps(log, indent=2) + '\n', encoding='ascii')
    plot(frame, rolling, out / 'timeline.png')
    return log
