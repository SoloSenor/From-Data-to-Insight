from contextlib import closing
from hashlib import sha256
from http.client import HTTPException
import json
from pathlib import Path
import re
import sqlite3
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, build_opener

import pandas as pd

from .demo import demo_api


class SourceError(RuntimeError):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


INPUTS = ('batches.sql', 'api-pages.json')
BASE = re.compile(r'http://127\.0\.0\.1:([1-9][0-9]{0,4})')
BATCH = re.compile(r'[0-9]{3}')
RETRYABLE = {429, 500, 502, 503, 504}
MAX_BODY = 1024 * 1024
SQL = '''SELECT b.batch_id, b.line_id, l.zone, b.mass_kg
FROM batches AS b JOIN lines AS l ON b.line_id = l.line_id
ORDER BY b.batch_id'''


def require(ok, message):
    if not ok:
        raise SourceError(message)


def read_sql(path):
    # The SQL script is a trusted fixture shipped with this chapter.
    with closing(sqlite3.connect(':memory:')) as conn:
        conn.executescript(Path(path).read_text(encoding='utf-8'))
        require(not conn.execute('PRAGMA foreign_key_check').fetchone(),
                'SQL foreign key check failed')
        require(conn.execute('SELECT COUNT(*) FROM batches').fetchone()[0] > 0,
                'SQL batch table is empty')
        require(not conn.execute('''SELECT 1 FROM batches
                   WHERE mass_kg IS NOT NULL AND
                   (typeof(mass_kg) != 'integer' OR mass_kg < 0)''').fetchone(),
                'SQL mass must be a nonnegative integer or NULL')
        frame = pd.read_sql_query(SQL, conn, dtype_backend='numpy_nullable',
                                  dtype={'mass_kg': 'Int64'})
    require(frame['batch_id'].is_unique and frame['batch_id'].str.fullmatch(
        '[0-9]{3}').fillna(False).all(), 'Invalid SQL batch ID')
    return frame


def no_duplicates(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, 'Duplicate JSON key')
        obj[key] = value
    return obj


def bad_constant(_):
    raise SourceError('Invalid JSON numeric constant')


def get_page(base, page, *, timeout=2, max_attempts=3, sleep=time.sleep):
    match = BASE.fullmatch(base)
    require(match and int(match.group(1)) <= 65535, 'Only the local demo URL is allowed')
    require(type(page) is int and page >= 1, 'Invalid page number')
    require(max_attempts >= 1 and timeout > 0, 'Invalid retry or timeout setting')
    opener = build_opener(ProxyHandler({}), NoRedirect())
    url = f'{base}/results?page={page}'
    for attempt in range(max_attempts):
        pause = min(0.25 * (2 ** min(attempt, 4)), 2)
        try:
            with opener.open(url, timeout=timeout) as response:
                require(response.status == 200, 'Expected HTTP 200')
                require(response.headers.get_content_type() == 'application/json',
                        'Expected application/json')
                raw = response.read(MAX_BODY + 1)
                require(len(raw) <= MAX_BODY, 'Response body too large')
            try:
                return json.loads(raw.decode('utf-8'), object_pairs_hook=no_duplicates,
                                  parse_constant=bad_constant)
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise SourceError('Invalid UTF-8 JSON response') from exc
        except HTTPError as exc:
            with exc:
                code = exc.code
                hint = exc.headers.get('Retry-After')
            if code not in RETRYABLE or attempt + 1 >= max_attempts:
                raise SourceError(f'HTTP {code}') from exc
            if hint is not None:
                hint = hint.strip()
                require(re.fullmatch(r'[0-9]{1,6}', hint) is not None,
                        'Unsupported Retry-After; stop rather than retry early')
                pause = int(hint)
                require(pause <= 2, 'Retry-After exceeds the exercise wait budget')
        except (URLError, TimeoutError, ConnectionError, HTTPException) as exc:
            if attempt + 1 >= max_attempts:
                raise SourceError('HTTP transport failed') from exc
        sleep(pause)
    raise SourceError('Retry budget exhausted')


def collect(fetch, *, max_pages=20):
    require(max_pages >= 1, 'Invalid page limit')
    page, visited, seen, rows = 1, [], set(), []
    while page is not None:
        require(type(page) is int and 1 <= page <= 100000, 'Invalid next page')
        require(page not in visited, 'Pagination loop')
        require(len(visited) < max_pages, 'Pagination limit exceeded')
        obj = fetch(page)
        visited.append(page)
        require(isinstance(obj, dict) and set(obj) == {'items', 'next_page'}
                and isinstance(obj['items'], list), 'Invalid page schema')
        for row in obj['items']:
            require(isinstance(row, dict) and set(row) == {'batch_id', 'iron_pct'},
                    'Invalid result schema')
            key, value = row['batch_id'], row['iron_pct']
            require(isinstance(key, str) and BATCH.fullmatch(key), 'Invalid API batch ID')
            require(key not in seen, 'Duplicate API batch ID')
            require(value is None or (type(value) in (int, float) and 0 <= value <= 100),
                    'Invalid API iron percentage')
            seen.add(key)
            rows.append((key, value))
        page = obj['next_page']
    frame = pd.DataFrame(rows, columns=['batch_id', 'iron_pct']).astype(
        {'batch_id': 'string', 'iron_pct': 'Float64'})
    return frame, visited


def reconcile(batches, results):
    both = batches.merge(results, on='batch_id', how='outer', indicator=True,
                         validate='one_to_one', sort=True)
    both['result_state'] = 'measured'
    both.loc[both['iron_pct'].isna(), 'result_state'] = 'missing_measurement'
    both.loc[both['_merge'].eq('left_only'), 'result_state'] = 'no_api_record'
    both.loc[both['_merge'].eq('right_only'), 'result_state'] = 'unmatched_api'
    order = ['batch_id', 'line_id', 'zone', 'mass_kg', 'iron_pct', 'result_state']
    return (both.loc[~both['_merge'].eq('right_only'), order].reset_index(drop=True),
            both.loc[both['_merge'].eq('right_only'), ['batch_id', 'iron_pct']]
            .reset_index(drop=True))


def build(data, out):
    data, out = Path(data), Path(out)
    batches = read_sql(data / INPUTS[0])
    with demo_api(data / INPUTS[1]) as base:
        results, pages = collect(lambda page: get_page(base, page))
    table, orphans = reconcile(batches, results)
    quality = {'sql_batches': len(batches), 'api_records': len(results),
               'api_pages': pages, 'missing_sql_mass': int(table['mass_kg'].isna().sum()),
               'batch_result_states': {state: int(table['result_state'].eq(state).sum())
                                       for state in ('measured', 'missing_measurement',
                                                     'no_api_record')},
               'unmatched_api_records': len(orphans),
               'input_sha256': {p: sha256((data / p).read_bytes()).hexdigest()
                                for p in INPUTS}}
    out.mkdir(parents=True, exist_ok=False)
    table.to_csv(out / 'analysis.csv', index=False, lineterminator='\n')
    orphans.to_csv(out / 'unmatched-api.csv', index=False, lineterminator='\n')
    (out / 'quality.json').write_text(json.dumps(quality, indent=2) + '\n', encoding='ascii')
    return quality
