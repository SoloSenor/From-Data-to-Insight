"""Audit synthetic events using event time and a separate arrival cutoff."""
import csv
from datetime import date, datetime, timezone
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

import jdatetime
import pandas as pd

ZONE = ZoneInfo('Asia/Tehran')
START, END = '2025-06-01', '2025-06-05'
AS_OF = '2025-06-05T12:00:00+03:30'
COVERED_THROUGH = '2025-06-04T12:00:00+03:30'
HEADER = ('event_id', 'event_at', 'received_at', 'kg')
STAMP = (r'[0-9]{4}-[0-9]{2}-[0-9]{2}T(?:[01][0-9]|2[0-3]):[0-5][0-9]:'
         r'[0-5][0-9](?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])')
STATUSES = ('included', 'outside_window', 'not_yet_received', 'missing_timestamp',
            'invalid_timestamp', 'invalid_weight', 'arrival_before_event')


def parse_stamp(text):
    if re.fullmatch(STAMP, text) is None or text.endswith('-00:00'):
        raise ValueError('An explicit, known UTC offset is required.')
    dt = datetime.fromisoformat(text.replace('Z', '+00:00'))
    if not 2000 <= dt.year <= 2099:
        raise ValueError('Timestamp outside the workshop year range.')
    return dt.astimezone(timezone.utc)


def csv_text(fields, rows):
    buf = StringIO(newline='')
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(fields)
    writer.writerows(rows)
    return buf.getvalue()


def read_rows(raw):
    reader = csv.reader(StringIO(raw.decode('ascii'), newline=''), strict=True)
    if tuple(next(reader, [])) != HEADER:
        raise ValueError('Unexpected CSV header.')
    seen = set()
    for row in reader:
        if len(row) != len(HEADER):
            raise ValueError('Unexpected CSV row width.')
        event_id = row[0]
        if not re.fullmatch(r'E[0-9]+', event_id) or event_id in seen:
            raise ValueError('Invalid or repeated event_id.')
        seen.add(event_id)
        yield row


def local_boundary(text):
    d = date.fromisoformat(text)
    if text != d.isoformat() or not 2000 <= d.year <= 2099:
        raise ValueError('Expected YYYY-MM-DD in the workshop year range.')
    return pd.Timestamp(text).tz_localize(ZONE, ambiguous='raise', nonexistent='raise')


def render(raw, *, start=START, end=END, as_of=AS_OF, covered_through=COVERED_THROUGH):
    first, last = local_boundary(start), local_boundary(end)
    cutoff, coverage = parse_stamp(as_of), parse_stamp(covered_through)
    if not (first < last and (date.fromisoformat(end) - date.fromisoformat(start)).days <= 366):
        raise ValueError('The reporting window must contain 1 to 366 local days.')
    if coverage > cutoff:
        raise ValueError('Coverage cannot extend past the arrival cutoff.')
    rows = list(read_rows(raw))
    buckets = dict.fromkeys(STATUSES, 0)
    audit, included = [], []
    for event_id, event_text, received_text, weight in rows:
        day, event_iso, received_iso = '', '', ''
        late = ''
        try:
            if not received_text:
                status = 'missing_timestamp'
            else:
                received = parse_stamp(received_text)
                received_iso = received.isoformat()
                if received >= cutoff:
                    status = 'not_yet_received'
                elif not event_text:
                    status = 'missing_timestamp'
                else:
                    event = parse_stamp(event_text)
                    event_iso = event.isoformat()
                    local = event.astimezone(ZONE)
                    day = local.date().isoformat()
                    if received < event:
                        status = 'arrival_before_event'
                    elif not re.fullmatch(r'0|[1-9][0-9]{0,5}', weight):
                        status = 'invalid_weight'
                    elif not first <= event < last:
                        status = 'outside_window'
                    else:
                        status = 'included'
                        late = int(received.astimezone(ZONE).date() > local.date())
                        included.append((event, int(weight), late))
        except ValueError:
            status = 'invalid_timestamp'
        buckets[status] += 1
        audit.append((event_id, event_text, received_text, weight, event_iso,
                      received_iso, day, status, late))

    marks = pd.date_range(first, last, freq='D', inclusive='both')
    index = marks[:-1]
    daily = pd.DataFrame(index=index)
    if included:
        events = pd.DataFrame(included, columns=['event_utc', 'kg', 'late'])
        events.index = pd.to_datetime(events.pop('event_utc'), utc=True).dt.tz_convert(ZONE)
        r = events.sort_index().resample('D', closed='left', label='left')
        daily['kg'] = r['kg'].sum(min_count=1).reindex(index).astype('Int64')
        daily['n'] = r.size().reindex(index, fill_value=0)
        daily['late'] = r['late'].sum().reindex(index, fill_value=0)
    else:
        daily['kg'] = pd.array([pd.NA] * len(index), dtype='Int64')
        daily['n'], daily['late'] = 0, 0
    output = []
    for left, right, kg, n, late in zip(index, marks[1:], daily['kg'], daily['n'], daily['late']):
        d = left.date()
        bucket = 'closed' if right <= coverage else 'partial' if left < coverage else 'not_covered'
        output.append((d.isoformat(), jdatetime.date.fromgregorian(date=d).isoformat(),
                       bucket, n, '' if pd.isna(kg) else kg, late))
    total_kg = sum(kg for _, kg, _ in included)
    if (sum(buckets.values()) != len(rows) or int(daily['n'].sum()) != buckets['included']
            or sum(map(int, daily['kg'].dropna())) != total_kg
            or not daily['kg'].isna().equals(daily['n'].eq(0))
            or int(daily['late'].sum()) != sum(late for _, _, late in included)):
        raise RuntimeError('Temporal reconciliation failed.')
    lineage = dict(input_sha256=sha256(raw).hexdigest(), timezone=ZONE.key,
                   start_local=start, end_local_exclusive=end, as_of_utc=cutoff.isoformat(),
                   covered_through_utc=coverage.isoformat(), input_rows=len(rows),
                   status_counts=buckets, included_kg=total_kg)
    return {
        'audit.csv': csv_text(HEADER + ('event_utc', 'received_utc', 'event_day_local',
                                       'status', 'late_local_day'), audit),
        'daily.csv': csv_text(('day_local', 'day_jalali', 'coverage', 'event_count',
                               'observed_kg', 'late_count'), output),
        'lineage.json': json.dumps(lineage, indent=2) + '\n',
        'report.txt': (f'Synthetic event-time audit\ninput_rows={len(rows)}\n'
                       f'included_rows={buckets["included"]}\nincluded_kg={total_kg}\n'),
    }


def load(directory):
    return render((Path(directory) / 'events.csv').read_bytes())
