"""Classify synthetic lab events without changing their raw values."""
import csv
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import StringIO
import json
import re

import pandas as pd

HEADER = ('row_id', 'sample_id', 'test_id', 'replicate', 'product', 'moisture_pct')
NUMBER = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)')


def parse(raw):
    reader = csv.reader(StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    if tuple(next(reader, [])) != HEADER:
        raise ValueError('Unexpected CSV header.')
    rows, used = [], set()
    for cells in reader:
        if len(cells) != len(HEADER):
            raise ValueError('Unexpected CSV row width.')
        row = dict(zip(HEADER, cells))
        if not re.fullmatch(r'R[0-9]+', row['row_id']) or row['row_id'] in used:
            raise ValueError('Invalid or repeated row_id.')
        if not (re.fullmatch(r'S[0-9]+', row['sample_id']) and row['test_id'] == 'M'
                and re.fullmatch(r'[1-9][0-9]*', row['replicate'])
                and row['product'] in ('A', 'B', 'C')):
            raise ValueError('Invalid event key or product.')
        used.add(row['row_id'])
        rows.append(row)
    return rows


def measurement(token):
    if token == '':
        return 'missing', None
    if not NUMBER.fullmatch(token):
        return 'invalid_token', None
    try:
        value = Decimal(token)
    except InvalidOperation:
        return 'invalid_token', None
    if not 0 <= value <= 100:
        return 'outside_physical_domain', None
    return 'valid', float(value)


def fences(values, min_n=5):
    if len(values) < min_n:
        return 'small_group', None
    q1, q3 = pd.Series(values, dtype='float64').quantile([.25, .75], interpolation='linear')
    iqr = q3 - q1
    if iqr == 0:
        return 'zero_iqr', None
    return 'evaluated', (float(q1 - 1.5 * iqr), float(q3 + 1.5 * iqr))


def outside(value, bounds):
    return value < bounds[0] or value > bounds[1]


def csv_text(fields, rows):
    buf = StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def mean_text(values):
    return f'{sum(values) / len(values):.4f}' if values else ''


def render(raw):
    rows = parse(raw)
    events = {}
    for row in rows:
        key = tuple(row[k] for k in ('sample_id', 'test_id', 'replicate'))
        payload = (row['product'], row['moisture_pct'])
        variants = events.setdefault(key, {})
        row['representative'] = variants.setdefault(payload, row['row_id'])
        row['key'] = key
        row['value_status'], row['value'] = measurement(row['moisture_pct'])
    groups = {}
    for row in rows:
        conflict = len(events[row['key']]) > 1
        duplicate = row['representative'] != row['row_id']
        row['event_status'] = 'conflict' if conflict else 'consistent'
        row['copy_status'] = 'copy' if duplicate else 'first_payload'
        row['screen'] = 'not_eligible'
        if conflict:
            row['action'] = 'review_conflict'
        elif duplicate:
            row['action'] = 'exclude_copy'
        elif row['value_status'] != 'valid':
            row['action'] = 'exclude_unusable'
        else:
            row['action'] = 'keep'
            groups.setdefault(row['product'], []).append(row)
    comparison = []
    for product in sorted({row['product'] for row in rows}):
        selected = groups.get(product, [])
        baseline = [row['value'] for row in selected]
        status, bounds = fences(baseline)
        for row in selected:
            row['screen'] = status
            if bounds is not None:
                row['screen'] = 'flagged' if outside(row['value'], bounds) else 'inside'
            if row['screen'] == 'flagged':
                row['action'] = 'keep_flagged_for_review'
        filtered = [r['value'] for r in selected if r['screen'] != 'flagged']
        raw_valid = [r['value'] for r in rows if r['product'] == product
                     and r['value_status'] == 'valid']
        comparison.append(dict(product=product, screen_status=status,
                               raw_valid_n=len(raw_valid), raw_valid_mean=mean_text(raw_valid),
                               baseline_n=len(baseline), baseline_mean=mean_text(baseline),
                               flagged_n=len(baseline) - len(filtered),
                               sensitivity_n=len(filtered), sensitivity_mean=mean_text(filtered),
                               lower=f'{bounds[0]:.4f}' if bounds else '',
                               upper=f'{bounds[1]:.4f}' if bounds else ''))
    good = [row for row in rows if row['action'].startswith('keep')]
    audit_fields = HEADER + ('representative', 'event_status', 'copy_status',
                             'value_status', 'screen', 'action')
    view_fields = HEADER + ('screen',)
    comparison_fields = ('product', 'screen_status', 'raw_valid_n', 'raw_valid_mean',
                         'baseline_n', 'baseline_mean', 'flagged_n', 'sensitivity_n',
                         'sensitivity_mean', 'lower', 'upper')
    metrics = dict(raw_rows=len(rows), event_keys=len(events),
                   copy_rows=sum(r['copy_status'] == 'copy' for r in rows),
                   conflict_events=sum(len(v) > 1 for v in events.values()),
                   conflict_rows=sum(r['event_status'] == 'conflict' for r in rows),
                   baseline_rows=len(good),
                   flagged_rows=sum(r['screen'] == 'flagged' for r in good))
    report = 'Synthetic QC teaching report\n' + ''.join(f'{k}={v}\n' for k, v in metrics.items())
    report += 'Flags are retained in the baseline. Not for product release.\n'
    lineage = dict(input_sha256=sha256(raw).hexdigest(), **metrics,
                   quantile_interpolation='linear', iqr_multiplier=1.5,
                   minimum_group_size=5, modified_raw_values=False)
    select = lambda fields, records: ({k: r[k] for k in fields} for r in records)
    return {'audit.csv': csv_text(audit_fields, select(audit_fields, rows)),
            'baseline.csv': csv_text(view_fields, select(view_fields, good)),
            'comparison.csv': csv_text(comparison_fields, comparison),
            'lineage.json': json.dumps(lineage, indent=2) + '\n', 'report.txt': report}
