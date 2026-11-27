from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError
from email.message import Message

import pandas as pd

from source_audit.core import SourceError, build, collect, get_page, read_sql, reconcile
from source_audit.demo import demo_api

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
BASE = 'http://127.0.0.1:1234'


def response(body=b'{"items":[],"next_page":null}', status=200,
             content_type='application/json'):
    obj = Mock()
    obj.status = status
    obj.headers = Message()
    obj.headers['Content-Type'] = content_type
    obj.read.return_value = body
    ctx = Mock()
    ctx.__enter__ = Mock(return_value=obj)
    ctx.__exit__ = Mock(return_value=False)
    return ctx


def http_error(code, retry_after=None):
    headers = Message()
    if retry_after is not None:
        headers['Retry-After'] = retry_after
    return HTTPError(BASE, code, 'test', headers, None)


class ContractTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def test_sql_schema_order_and_missing_mass(self):
        x = read_sql(DATA / 'batches.sql')
        self.assertEqual(x['batch_id'].tolist(), ['001', '002', '003', '004', '005'])
        self.assertEqual(str(x['mass_kg'].dtype), 'Int64')
        self.assertEqual(x.at[1, 'mass_kg'], 0)
        self.assertTrue(pd.isna(x.at[2, 'mass_kg']))

    def test_sql_rejects_invalid_mass_and_links(self):
        p = self.tmp / 'input.sql'
        base = (DATA / 'batches.sql').read_text(encoding='ascii')
        cases = [("UPDATE batches SET mass_kg = 1.5;", 'nonnegative integer'),
                 ("UPDATE batches SET batch_id = 'A00' WHERE batch_id = '001';", 'batch ID'),
                 ("PRAGMA foreign_keys=OFF; DELETE FROM lines;", 'foreign key'),
                 ("DELETE FROM batches;", 'empty')]
        for suffix, message in cases:
            with self.subTest(suffix=suffix), self.assertRaisesRegex(SourceError, message):
                p.write_text(base + suffix, encoding='ascii')
                read_sql(p)

    def test_get_pages_over_actual_loopback_http(self):
        with demo_api(DATA / 'api-pages.json') as base:
            x, visited = collect(lambda page: get_page(base, page))
            with self.assertRaisesRegex(SourceError, 'HTTP 404'):
                get_page(base, 99)
        self.assertEqual(visited, [1, 2])
        self.assertEqual(x['batch_id'].tolist(), ['001', '002', '004', '005', '999'])
        self.assertEqual(str(x['iron_pct'].dtype), 'Float64')

    def test_http_429_obeys_retry_after(self):
        with patch('source_audit.core.build_opener') as opener:
            call = opener.return_value.open
            call.side_effect = [http_error(429, '2'), response()]
            wait = Mock()
            got = get_page(BASE, 1, sleep=wait)
            self.assertEqual(got, {'items': [], 'next_page': None})
            self.assertEqual(call.call_count, 2)
            wait.assert_called_once_with(2)
            self.assertEqual(call.call_args.kwargs['timeout'], 2)

    def test_http_503_and_transport_retry_budget(self):
        with patch('source_audit.core.build_opener') as opener:
            call = opener.return_value.open
            call.side_effect = [URLError('test'), http_error(503), http_error(503)]
            delays = []
            with self.assertRaisesRegex(SourceError, 'HTTP 503'):
                get_page(BASE, 1, sleep=delays.append)
            self.assertEqual(call.call_count, 3)
            self.assertEqual(delays, [0.25, 0.5])

    def test_http_transport_exhaustion(self):
        with patch('source_audit.core.build_opener') as opener:
            opener.return_value.open.side_effect = TimeoutError
            with self.assertRaisesRegex(SourceError, 'transport failed'):
                get_page(BASE, 2, max_attempts=1)

    def test_http_permanent_or_excessive_retry_does_not_repeat(self):
        for code, hint in [(401, None), (403, None), (404, None), (302, None),
                           (429, '20'), (429, 'Wed, 01 Jan 2025 00:00:00 GMT')]:
            with self.subTest(code=code, hint=hint), patch('source_audit.core.build_opener') as op:
                op.return_value.open.side_effect = http_error(code, hint)
                wait = Mock()
                with self.assertRaises(SourceError):
                    get_page(BASE, 1, sleep=wait)
                self.assertEqual(op.return_value.open.call_count, 1)
                wait.assert_not_called()

    def test_http_rejects_invalid_payload(self):
        cases = [(response(status=201), 'HTTP 200'),
                 (response(content_type='text/html'), 'application/json'),
                 (response(b'x' * (1024 * 1024 + 1)), 'too large'),
                 (response(b'{'), 'Invalid UTF-8 JSON'),
                 (response(b'\xff'), 'Invalid UTF-8 JSON'),
                 (response(b'{"a":1,"a":2}'), 'Duplicate JSON key'),
                 (response(b'{"a":NaN}'), 'numeric constant')]
        for ctx, message in cases:
            with self.subTest(message=message), patch('source_audit.core.build_opener') as op:
                op.return_value.open.return_value = ctx
                with self.assertRaisesRegex(SourceError, message):
                    get_page(BASE, 1)
                self.assertEqual(op.return_value.open.call_count, 1)

    def test_get_is_local_only(self):
        for base in ('https://example.invalid', 'http://127.0.0.1:70000',
                     BASE + '/other', 'http://localhost:1234'):
            with self.subTest(base=base), self.assertRaisesRegex(SourceError, 'local demo'):
                get_page(base, 1)

    def test_collect_accepts_empty_page_before_end(self):
        pages = {1: {'items': [], 'next_page': 2}, 2: {'items': [], 'next_page': None}}
        x, visited = collect(pages.__getitem__)
        self.assertEqual(visited, [1, 2])
        self.assertEqual(x.shape, (0, 2))

    def test_collect_rejects_loops_limits_and_invalid_next_page(self):
        for nxt, limit, error in [(1, 5, 'loop'), (2, 1, 'limit'),
                                  (True, 3, 'next page'), ('2', 3, 'next page'),
                                  (0, 3, 'next page')]:
            with self.subTest(nxt=nxt), self.assertRaisesRegex(SourceError, error):
                collect(lambda _: {'items': [], 'next_page': nxt}, max_pages=limit)

    def test_collect_validates_page_and_row_contract(self):
        for obj in ([], {}, {'items': {}, 'next_page': None}):
            with self.subTest(obj=obj), self.assertRaisesRegex(SourceError, 'page schema'):
                collect(lambda _: obj)
        for row in ({'batch_id': '001'}, {'batch_id': 1, 'iron_pct': 0},
                    {'batch_id': '001', 'iron_pct': False},
                    {'batch_id': '001', 'iron_pct': float('inf')},
                    {'batch_id': '001', 'iron_pct': '0'},
                    {'batch_id': '001', 'iron_pct': -1}):
            with self.subTest(row=row), self.assertRaises(SourceError):
                collect(lambda _: {'items': [row], 'next_page': None})

    def test_duplicate_ids_across_pages_are_rejected(self):
        def fetch(n):
            return {'items': [{'batch_id': '001', 'iron_pct': 67}],
                    'next_page': 2 if n == 1 else None}
        with self.assertRaisesRegex(SourceError, 'Duplicate API batch ID'):
            collect(fetch)

    def test_empty_api_does_not_drop_sql_rows(self):
        empty, _ = collect(lambda p: {'items': [], 'next_page': None})
        table, orphan = reconcile(read_sql(DATA / 'batches.sql'), empty)
        self.assertEqual(table['result_state'].tolist(), ['no_api_record'] * 5)
        self.assertTrue(orphan.empty)

    def test_end_to_end_output_and_hashes(self):
        out = self.tmp / 'out'
        q = build(DATA, out)
        self.assertEqual(q['batch_result_states'], {'measured': 3, 'missing_measurement': 1,
                                                   'no_api_record': 1})
        self.assertEqual(q['unmatched_api_records'], 1)
        self.assertEqual(q['missing_sql_mass'], 1)
        self.assertEqual(set(q['input_sha256']), {'batches.sql', 'api-pages.json'})
        for name, hash_ in q['input_sha256'].items():
            self.assertEqual(sha256((DATA / name).read_bytes()).hexdigest(), hash_)
        self.assertEqual({p.name for p in out.iterdir()},
                         {'analysis.csv', 'unmatched-api.csv', 'quality.json'})
        for p in out.iterdir():
            self.assertEqual(p.read_bytes(), (ROOT / 'outputs' / p.name).read_bytes())
        x = pd.read_csv(out / 'analysis.csv', dtype={'batch_id': 'string'}).set_index('batch_id')
        self.assertEqual(x.at['002', 'iron_pct'], 0)
        self.assertEqual(x.at['003', 'result_state'], 'no_api_record')
        self.assertEqual(x.at['004', 'result_state'], 'missing_measurement')

    def test_incomplete_fetch_writes_no_output(self):
        d = self.tmp / 'data'
        shutil.copytree(DATA, d)
        p = d / 'api-pages.json'
        pages = json.loads(p.read_text())
        del pages['2']
        p.write_text(json.dumps(pages), encoding='ascii')
        out = self.tmp / 'out'
        with self.assertRaisesRegex(SourceError, 'HTTP 404'):
            build(d, out)
        self.assertFalse(out.exists())

    def test_existing_destination_is_not_overwritten(self):
        p = self.tmp / 'sentinel'
        p.write_text('keep', encoding='ascii')
        with self.assertRaises(FileExistsError):
            build(DATA, self.tmp)
        self.assertEqual(list(self.tmp.iterdir()), [p])
        self.assertEqual(p.read_text(), 'keep')


class TeachingTests(TestCase):
    pass


def run_item(item):
    def test(self):
        path = ROOT / item['file']
        code = path.read_text(encoding='ascii')
        out, err = StringIO(), StringIO()
        kind = None
        with redirect_stdout(out), redirect_stderr(err):
            try:
                exec(compile(code, str(path), 'exec'), {'__name__': '__main__'})
            except Exception as exc:
                kind = type(exc).__name__
        self.assertEqual(kind, item['exception'])
        self.assertEqual(out.getvalue(), item['stdout'])
        self.assertEqual(err.getvalue(), '')
        self.assertTrue(out.getvalue().isascii())
        if 'correct_stdout' in item:
            self.assertNotEqual(out.getvalue(), item['correct_stdout'])
    return test


catalog = json.loads((ROOT / 'examples/catalog.json').read_text(encoding='ascii'))
for category, items in catalog.items():
    for item in items:
        setattr(TeachingTests, 'test_' + category + '_' + item['id'], run_item(item))
