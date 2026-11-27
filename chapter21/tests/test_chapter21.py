import csv
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from time_audit.core import load, parse_stamp, render

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
RAW = (DATA / 'events.csv').read_bytes()
CATALOG = json.loads((ROOT / 'examples/catalog.json').read_text())
EMPTY = RAW.splitlines(keepends=True)[0]


def rows(text):
    return list(csv.DictReader(StringIO(text)))


class TeachingScripts(unittest.TestCase):
    pass


def make_test(item):
    def test(self):
        path = ROOT / item['file']
        self.assertTrue(path.read_text().isascii())
        out, err = StringIO(), StringIO()
        kind = None
        with redirect_stdout(out), redirect_stderr(err):
            try:
                runpy.run_path(str(path), run_name='__main__')
            except Exception as exc:
                kind = type(exc).__name__
        self.assertEqual((kind, out.getvalue(), err.getvalue()),
                         (item['exception'], item['stdout'], ''))
        if 'correct_stdout' in item:
            self.assertNotEqual(out.getvalue(), item['correct_stdout'])
    return test


for category in CATALOG.values():
    for item in category:
        setattr(TeachingScripts, 'test_' + item['id'], make_test(item))


class TemporalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = render(RAW)
        cls.audit = {r['event_id']: r for r in rows(cls.out['audit.csv'])}
        cls.daily = rows(cls.out['daily.csv'])
        cls.trace = json.loads(cls.out['lineage.json'])

    def test_catalog(self):
        self.assertEqual(tuple(map(len, CATALOG.values())), (30, 12, 8))

    def test_timestamp_validation(self):
        bad = ('2025-02-30T00:00:00Z', '2025-06-01T00:00:00', '2025-06-01T00:00:00-00:00',
               '2025-06-01T24:00:00Z', '2025-06-01T00:00:00+03:60', '1999-12-31T23:59:59Z',
               '2025-6-01T00:00:00Z', '2025-06-01T00:00:00.5Z', '2025-06-01T00:00:60Z')
        for item in bad:
            with self.subTest(item=item), self.assertRaises(ValueError):
                parse_stamp(item)

    def test_offsets_equivalent(self):
        self.assertEqual(parse_stamp('2025-06-01T00:30:00+03:30'), parse_stamp('2025-05-31T21:00:00Z'))

    def test_window_boundaries(self):
        expected = {'E01': 'included', 'E06': 'outside_window', 'E07': 'outside_window'}
        self.assertEqual({k: self.audit[k]['status'] for k in expected}, expected)

    def test_cutoff_is_exclusive(self):
        self.assertEqual(self.audit['E10']['status'], 'not_yet_received')
        new = render(RAW, as_of='2025-06-05T12:00:01+03:30')
        self.assertEqual(rows(new['daily.csv'])[-1]['observed_kg'], '9')

    def test_future_not_in_snapshot(self):
        self.assertEqual(self.audit['E05']['status'], 'not_yet_received')
        self.assertEqual(self.audit['E05']['event_utc'], '')
        later = render(RAW, as_of='2025-06-07T00:00:00+03:30')
        self.assertEqual(rows(later['daily.csv'])[-1]['observed_kg'], '18')

    def test_late_revises_same_local_day(self):
        prior = render(RAW, as_of='2025-06-05T08:00:00+03:30')
        self.assertEqual(rows(prior['daily.csv'])[0]['observed_kg'], '4')
        self.assertEqual(self.daily[0]['observed_kg'], '10')
        self.assertEqual(self.audit['E02']['late_local_day'], '1')
        self.assertEqual(self.audit['E02']['event_day_local'], '2025-06-01')

    def test_coverage_independent_from_observation(self):
        self.assertEqual([r['coverage'] for r in self.daily], ['closed', 'closed', 'closed', 'partial'])
        early = rows(render(RAW, covered_through='2025-06-02T00:00:00+03:30')['daily.csv'])
        self.assertEqual([r['coverage'] for r in early], ['closed', 'not_covered', 'not_covered', 'not_covered'])
        self.assertEqual([r['observed_kg'] for r in early], ['10', '', '0', '8'])

    def test_zero_and_missing(self):
        self.assertEqual([(r['event_count'], r['observed_kg']) for r in self.daily],
                         [('2', '10'), ('0', ''), ('1', '0'), ('1', '8')])

    def test_invalid_and_missing(self):
        self.assertEqual(self.audit['E08']['status'], 'invalid_timestamp')
        self.assertEqual(self.audit['E09']['status'], 'missing_timestamp')
        self.assertEqual(self.audit['E08']['event_at'], '2025-02-30T08:00:00+03:30')

    def test_bad_weight(self):
        modified = RAW.replace(b'00:10:00+03:30,4', b'00:10:00+03:30,-4')
        self.assertEqual(rows(render(modified)['audit.csv'])[0]['status'], 'invalid_weight')

    def test_arrival_before_event(self):
        modified = RAW.replace(b'2025-06-01T00:10:00+03:30', b'2025-05-31T23:50:00+03:30')
        self.assertEqual(rows(render(modified)['audit.csv'])[0]['status'], 'arrival_before_event')

    def test_received_first(self):
        modified = RAW.replace(b'2025-06-04T09:00:00+03:30', b'bad')
        self.assertEqual(rows(render(modified)['audit.csv'])[4]['status'], 'not_yet_received')

    def test_jalali(self):
        self.assertEqual([r['day_jalali'] for r in self.daily],
                         ['1404-03-11', '1404-03-12', '1404-03-13', '1404-03-14'])

    def test_empty_input(self):
        v = render(EMPTY)
        self.assertEqual(rows(v['audit.csv']), [])
        self.assertEqual([(r['event_count'], r['observed_kg']) for r in rows(v['daily.csv'])], [('0', '')] * 4)

    def test_sparse_both_ends(self):
        sub = EMPTY + RAW.splitlines(keepends=True)[3]
        self.assertEqual([r['observed_kg'] for r in rows(render(sub)['daily.csv'])], ['', '', '0', ''])

    def test_bad_structure(self):
        for sample in (b'', EMPTY + b'E99,next\n', RAW + RAW.splitlines(keepends=True)[1]):
            with self.subTest(sample=sample[-40:]), self.assertRaises(ValueError):
                render(sample)
        with self.assertRaises(csv.Error):
            render(EMPTY + b'E99,"unclosed')

    def test_bad_window(self):
        for args in ({'end': '2025-06-01'}, {'end': '2027-06-01'}, {'start': '20250601'},
                     {'covered_through': '2025-06-07T00:00:00Z'}):
            with self.subTest(args=args), self.assertRaises(ValueError):
                render(RAW, **args)

    def test_reconcile_and_hash(self):
        self.assertEqual(self.trace['input_sha256'], sha256(RAW).hexdigest())
        self.assertEqual(sum(self.trace['status_counts'].values()), 10)
        self.assertEqual(sum(int(r['event_count']) for r in self.daily), 4)
        self.assertEqual(sum(int(r['observed_kg']) for r in self.daily if r['observed_kg']), 18)
        self.assertEqual(self.trace['included_kg'], 18)

    def test_reference_artifacts(self):
        self.assertEqual(set(self.out), {p.name for p in (ROOT / 'outputs').iterdir()})
        for n, t in self.out.items():
            self.assertEqual((ROOT / 'outputs' / n).read_bytes(), t.encode('ascii'))

    def test_cli_and_raw_file_immutability(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / 'out'
            cmd = [sys.executable, '-m', 'time_audit', str(DATA), '--out-dir', str(dest)]
            first = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual((first.returncode, first.stdout, first.stderr), (0, self.out['report.txt'], ''))
            self.assertEqual({p.name: p.read_bytes() for p in dest.iterdir()},
                             {n: t.encode('ascii') for n, t in self.out.items()})
            second = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(second.returncode, 2)
            self.assertEqual((DATA / 'events.csv').read_bytes(), RAW)

    def test_cli_invalid_input_leaves_no_output(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / 'events.csv').write_bytes(b'bad\n')
            dest = folder / 'out'
            cmd = [sys.executable, '-m', 'time_audit', str(folder), '--out-dir', str(dest)]
            got = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(got.returncode, 2)
            self.assertIn('Error:', got.stderr)
            self.assertFalse(dest.exists())
