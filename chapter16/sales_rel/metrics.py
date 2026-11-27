"""Coverage and descriptive summaries for the sales chapter."""
import math

import numpy as np
import pandas as pd

from .source import CHANNELS, X, Y


def complete_pairs(frame):
    return frame.dropna(subset=[X, Y])


def describe_pairs(frame):
    """Compute correlations on the same paired records; no inferential test."""
    pairs = complete_pairs(frame)
    n = len(pairs)
    valid = n >= 3 and pairs[X].nunique() > 1 and pairs[Y].nunique() > 1
    return {
        'pairs': n,
        'pearson': float(pairs[X].corr(pairs[Y])) if valid else math.nan,
        'spearman': float(pairs[X].rank().corr(pairs[Y].rank())) if valid else math.nan,
    }


def make_report(frame):
    groups = [('ALL', frame)] + [(c, frame[frame['channel'] == c]) for c in CHANNELS]
    rows = []
    for name, data in groups:
        sales = data[Y]
        rows.append({'channel': name, 'orders': len(data), 'recorded': sales.count(),
                     'net_sum': sales.sum(min_count=1), 'net_median': sales.median() if sales.count() else np.nan,
                     **describe_pairs(data)})
    return pd.DataFrame(rows).set_index('channel')


def number(value, digits=2):
    return 'NA' if pd.isna(value) else f'{value:.{digits}f}'


def render_report(report):
    lines = ['Sales snapshot | amounts in CU',
             'Channel  Orders  Net_n  Net_sum  Net_med  Pair_n  Pearson  Spearman']
    for channel, row in report.iterrows():
        lines.append(f'{channel:<7} {row.orders:>7.0f} {row.recorded:>6.0f} '
                     f'{number(row.net_sum):>8} {number(row.net_median):>8} '
                     f'{row.pairs:>7.0f} {number(row.pearson, 3):>8} '
                     f'{number(row.spearman, 3):>9}')
    return '\n'.join(lines)
