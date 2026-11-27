"""Read, classify and summarize a small measurement matrix."""
import csv
from pathlib import Path
import re

import numpy as np

PROBES = ('probe_a_mm', 'probe_b_mm', 'probe_c_mm')
FIELDS = ('batch_id', 'target_mm', *PROBES)
BIAS_MM = (0.0, 1.0, -1.0)
TOLERANCE_MM = 2.0
MAX_MM = 1_000_000.0


class DataError(ValueError):
    """Signal an input contract failure without echoing the raw value."""


def parse_mm(value, number, column, *, optional=False):
    if optional and not value.strip():
        return float('nan')
    try:
        number_mm = float(value)
    except ValueError:
        raise DataError(f'invalid number at record {number}, {column}') from None
    if not 0 <= number_mm <= MAX_MM:
        raise DataError(f'out of range at record {number}, {column}')
    return number_mm


def load_readings(path):
    """Preserve row order and use NaN only for blank readings."""
    ids, targets, readings = [], [], []
    seen = set()
    try:
        with Path(path).open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.reader(stream, strict=True)
            if next(reader, None) != list(FIELDS):
                raise DataError('invalid header')
            for number, row in enumerate(reader, 1):
                if len(row) != len(FIELDS):
                    raise DataError(f'wrong field count at record {number}')
                key = row[0]
                if not re.fullmatch(r'[A-Za-z0-9_-]+', key):
                    raise DataError(f'invalid batch id at record {number}')
                if key in seen:
                    raise DataError(f'duplicate batch id at record {number}')
                seen.add(key)
                ids.append(key)
                targets.append(parse_mm(row[1], number, FIELDS[1]))
                readings.append([
                    parse_mm(value, number, column, optional=True)
                    for value, column in zip(row[2:], PROBES)
                ])
    except (csv.Error, UnicodeError):
        raise DataError('invalid CSV or encoding') from None
    return (ids, np.array(targets, dtype=np.float64),
            np.array(readings, dtype=np.float64).reshape(-1, len(PROBES)))


def safe_ratio(numerator, denominator):
    """Return NaN at positions with no eligible observations."""
    out = np.full(np.shape(numerator), np.nan)
    return np.divide(numerator, denominator, out=out, where=denominator > 0)


def analyze(target, raw):
    """Analyze float64 arrays produced by load_readings."""
    if (target.ndim != 1 or raw.shape != (target.size, len(PROBES))
            or raw.dtype != np.float64 or target.dtype != np.float64):
        raise DataError('invalid array shape or dtype')
    if not np.all((target >= 0) & (target <= MAX_MM)):
        raise DataError('invalid target range')
    valid = ~np.isnan(raw)
    if np.any(valid & ~((raw >= 0) & (raw <= MAX_MM))):
        raise DataError('invalid reading range')
    corrected = raw - np.array(BIAS_MM)
    absolute_error = np.abs(corrected - target[:, None])
    passing = valid & (absolute_error <= TOLERANCE_MM)
    return valid, passing, absolute_error


def format_stats(label, planned, observed, passed):
    rate = f'{passed / observed:.1%}' if observed else 'NA'
    return (f'{label},{planned},{observed},{planned - observed},'
            f'{passed},{observed - passed},{rate}')


def make_report(path):
    ids, target, raw = load_readings(path)
    valid, passing, _ = analyze(target, raw)
    lines = ['scope,planned,observed,missing,pass,fail,pass_rate_observed']
    lines.append(format_stats('ALL', raw.size, int(valid.sum()), int(passing.sum())))
    for label, planned, axis, labels in (
        ('batch', raw.shape[1], 1, ids),
        ('probe', raw.shape[0], 0, PROBES),
    ):
        observed = valid.sum(axis=axis).tolist()
        passed = passing.sum(axis=axis).tolist()
        for name, count, success in zip(labels, observed, passed):
            lines.append(format_stats(f'{label}:{name}', planned, count, success))
    return '\n'.join(lines)
