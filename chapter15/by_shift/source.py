"""Read one QC count record per batch from a strict CSV file."""
import csv
from pathlib import Path
import re

import pandas as pd


HEADER = ['batch', 'shift', 'checked', 'passed']
SHIFTS = frozenset({'A', 'B', 'C'})
MAX_COUNT = 10**9
MAX_ROWS = 100_000


def parse_count(text, line):
    if text == '':
        return pd.NA
    if not re.fullmatch(r'[0-9]{1,10}', text) or int(text) > MAX_COUNT:
        raise ValueError(f'Row {line}: invalid count')
    return int(text)


def read_batches(path):
    """Return typed counts; blank shift or paired blank counts are allowed."""
    records, seen = [], set()
    try:
        with Path(path).open(encoding='utf-8', newline='') as stream:
            reader = csv.reader(stream, strict=True)
            if next(reader, None) != HEADER:
                raise ValueError('Unexpected CSV header')
            for row in reader:
                line = reader.line_num
                if len(row) != len(HEADER):
                    raise ValueError(f'Row {line}: wrong column count')
                if len(records) >= MAX_ROWS:
                    raise ValueError('Too many rows')
                batch, shift, raw_checked, raw_passed = row
                if not re.fullmatch(r'[A-Z][0-9]{2,6}', batch) or batch in seen:
                    raise ValueError(f'Row {line}: invalid or duplicate batch')
                if shift and shift not in SHIFTS:
                    raise ValueError(f'Row {line}: unknown shift code')
                checked = parse_count(raw_checked, line)
                passed = parse_count(raw_passed, line)
                if pd.isna(checked) != pd.isna(passed):
                    raise ValueError(f'Row {line}: counts must be a pair')
                if not pd.isna(checked) and passed > checked:
                    raise ValueError(f'Row {line}: passed exceeds checked')
                records.append((batch, shift or pd.NA, checked, passed))
                seen.add(batch)
    except csv.Error as exc:
        raise ValueError('Malformed CSV') from exc
    return pd.DataFrame(records, columns=HEADER).astype({
        'batch': 'string', 'shift': 'string',
        'checked': 'Int64', 'passed': 'Int64',
    })
