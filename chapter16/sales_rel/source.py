"""Read one synthetic sales record per order."""
import csv
import math
from pathlib import Path
import re

import pandas as pd


HEADER = ['order_id', 'channel', 'discount_pct', 'net_total', 'units']
CHANNELS = ('Store', 'Web')
X, Y = 'discount_pct', 'net_total'


def optional_number(text, low, high, line):
    if text == '':
        return float('nan')
    try:
        value = float(text)
    except ValueError as exc:
        raise ValueError(f'Row {line}: invalid numeric value') from exc
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f'Row {line}: numeric value out of range')
    return value


def read_orders(path):
    records, ids = [], set()
    try:
        with Path(path).open(encoding='utf-8', newline='') as stream:
            reader = csv.reader(stream, strict=True)
            if next(reader, None) != HEADER:
                raise ValueError('Unexpected sales CSV header')
            for row in reader:
                line = reader.line_num
                if len(row) != len(HEADER):
                    raise ValueError(f'Row {line}: wrong column count')
                order_id, channel, discount, total, units = row
                if not re.fullmatch('[A-Z][0-9]{2,8}', order_id) or order_id in ids:
                    raise ValueError(f'Row {line}: invalid or duplicate order ID')
                if channel not in CHANNELS:
                    raise ValueError(f'Row {line}: unknown channel')
                if not re.fullmatch('[0-9]{1,3}', units) or not 1 <= int(units) <= 100:
                    raise ValueError(f'Row {line}: invalid unit count')
                x = optional_number(discount, 0, 100, line)
                y = optional_number(total, 0, 10**9, line)
                records.append((order_id, channel, x, y, int(units)))
                ids.add(order_id)
    except csv.Error as exc:
        raise ValueError('Malformed sales CSV') from exc
    return pd.DataFrame(records, columns=HEADER).astype({
        'order_id': 'string', 'channel': 'string', X: 'float64',
        Y: 'float64', 'units': 'int64',
    })
