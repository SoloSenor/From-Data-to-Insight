"""Apply the versioned quality rules without modifying source records."""
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import re

from .source import HEADER

RULE_VERSION = 'qc-batches-v1'
MAX_LAG_HOURS = 24
MAX_COUNT = 1_000_000
LINES = ('L1', 'L2')


@dataclass(frozen=True, order=True)
class Issue:
    record_no: int
    rule: str
    field: str


def parse_utc(value):
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z', value):
        raise ValueError('Use UTC format YYYY-MM-DDTHH:MM:SSZ')
    try:
        return datetime.fromisoformat(value[:-1] + '+00:00')
    except ValueError as exc:
        raise ValueError('Invalid UTC calendar value') from exc


def valid_id(value):
    return re.fullmatch(r'B[0-9]{3}', value) is not None


def count_value(value):
    if not re.fullmatch(r'[0-9]{1,7}', value) or int(value) > MAX_COUNT:
        return None
    return int(value)


def validate(snapshot, as_of):
    """Return stable, field-level findings and one-based record numbers."""
    if as_of.tzinfo is None or as_of.utcoffset() != timedelta(0):
        raise ValueError('Audit cutoff must be timezone-aware UTC')
    ids = Counter(row[0] for row in snapshot.rows if valid_id(row[0]))
    issues = []
    for num, row in enumerate(snapshot.rows, 1):
        def add(rule, field):
            issues.append(Issue(num, rule, field))

        batch_id, line, checked, passed, tested, ingested = row
        for field, value in zip(HEADER, row):
            if value == '':
                add('missing', field)
        if batch_id and not valid_id(batch_id):
            add('invalid_id', 'batch_id')
        if ids[batch_id] > 1:
            add('duplicate_id', 'batch_id')
        if line and line not in LINES:
            add('invalid_line', 'line')
        a, b = count_value(checked), count_value(passed)
        for field, raw, number in [('checked', checked, a), ('passed', passed, b)]:
            if raw and number is None:
                add('invalid_count', field)
        if a is not None and b is not None and b > a:
            add('passed_gt_checked', 'checked|passed')
        times = []
        for field, value in [('tested_at', tested), ('ingested_at', ingested)]:
            parsed = None
            if value:
                try:
                    parsed = parse_utc(value)
                except ValueError:
                    add('invalid_timestamp', field)
            times.append(parsed)
        event, load = times
        future = any(t is not None and t > as_of for t in times)
        if future:
            add('after_cutoff', 'tested_at|ingested_at')
        if event is None or load is None:
            continue
        if load < event:
            add('reversed_timestamps', 'tested_at|ingested_at')
        elif not future and load - event > timedelta(hours=MAX_LAG_HOURS):
            add('late_ingest', 'tested_at|ingested_at')
    return sorted(issues)


def profile(snapshot):
    """Profile raw tokens, not inferred values or the expected population."""
    result = []
    for i, field in enumerate(HEADER):
        values = [row[i] for row in snapshot.rows if row[i] != '']
        result.append({'field': field, 'rows': len(snapshot.rows),
                       'blank': len(snapshot.rows) - len(values),
                       'distinct_nonblank_raw': len(set(values))})
    return result


def utc_text(value):
    return value.astimezone(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')
