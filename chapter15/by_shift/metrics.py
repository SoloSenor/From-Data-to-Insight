"""Compute exposure-weighted and equal-batch QC summaries."""
import pandas as pd


KEYS = dict(dropna=False, sort=True, observed=True)


def ratio(numerator, denominator):
    return numerator.div(denominator.where(denominator.gt(0)))


def mark_batches(batches):
    out = batches.assign(rate=ratio(batches['passed'], batches['checked']))
    groups = out.groupby('shift', **KEYS)
    pairs = groups[['passed', 'checked']].transform('sum', min_count=1)
    out['shift_rate'] = ratio(pairs['passed'], pairs['checked'])
    out['gap'] = out['rate'] - out['shift_rate']
    return out


def rollup(groups):
    counts = groups.agg(
        rows=('checked', 'size'), recorded=('checked', 'count'),
        eligible=('rate', 'count'), batch_mean=('rate', 'mean'),
    )
    sums = groups[['checked', 'passed']].sum(min_count=1)
    out = counts.join(sums)
    out['item_rate'] = ratio(out['passed'], out['checked'])
    return out


def make_report(batches, min_checked=120):
    if type(min_checked) is not int or min_checked < 1:
        raise ValueError('min_checked must be a positive integer')
    marked = mark_batches(batches)
    shifts = rollup(marked.groupby('shift', **KEYS))
    shifts.index = shifts.index.fillna('UNKNOWN')
    overall_key = pd.Series('ALL', index=marked.index, name='shift')
    overall = rollup(marked.groupby(overall_key, **KEYS))
    if marked.empty:
        overall = overall.reindex(['ALL'])
        for column in ('rows', 'recorded', 'eligible'):
            overall[column] = overall[column].fillna(0).astype('int64')
    out = pd.concat([shifts, overall])
    out['flag'] = [
        'NO_DATA' if pd.isna(n) else 'NO_CHECK' if n == 0
        else 'LOW_N' if n < min_checked else 'OK'
        for n in out['checked']
    ]
    return out


def percent(value):
    return 'NA' if pd.isna(value) else f'{value:.2%}'


def measure(value):
    return 'NA' if pd.isna(value) else str(int(value))


def render_report(out):
    lines = ['shift rows rec elig chk pass item% batch% flag']
    for shift, row in out.iterrows():
        values = [measure(row[k]) for k in
                  ['rows', 'recorded', 'eligible', 'checked', 'passed']]
        rates = [percent(row[k]) for k in ['item_rate', 'batch_mean']]
        lines.append(' '.join([str(shift), *values, *rates, row['flag']]))
    return '\n'.join(lines)
