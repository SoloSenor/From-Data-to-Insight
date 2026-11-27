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

from ship_join.core import BATCH, SITE, load, read_batch, read_rows, render

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
NAMES = ('jan.csv', 'feb.csv', 'sites.csv')
RAW = tuple((DATA / name).read_bytes() for name in NAMES)
CATALOG = json.loads((ROOT / 'examples/catalog.json').read_text())
EMPTY = b'shipment_id,site_id,kg\n'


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


class ReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = render(*RAW)
        cls.joined = rows(cls.out['joined.csv'])
        cls.lineage = json.loads(cls.out['lineage.json'])

    def test_catalog_shape(self):
        self.assertEqual(tuple(map(len, CATALOG.values())), (30, 12, 8))
        self.assertEqual(sum(bool(i['exception']) for i in CATALOG['intentional']), 3)

    def test_headers_must_match(self):
        for bad in (b'site_id,shipment_id,kg\n', b'shipment_id,site_id,weight\n', b''):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'header'):
                read_rows(bad, BATCH)

    def test_row_width(self):
        for bad in (b'T1,001\n', b'T1,001,1,extra\n'):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'width'):
                read_rows(EMPTY + bad, BATCH)

    def test_malformed_csv(self):
        with self.assertRaises(csv.Error):
            read_rows(EMPTY + b'T1,001,"1', BATCH)

    def test_bom(self):
        self.assertEqual(read_rows(b'\xef\xbb\xbf' + RAW[2], SITE).iloc[0]['site_id'], '001')

    def test_bad_site_keys(self):
        for bad in (b'', b'1', b'None', b' 001'):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'site_id'):
                read_batch(EMPTY + b'T1,' + bad + b',1\n', 'Jan')

    def test_bad_shipment_id(self):
        with self.assertRaisesRegex(ValueError, 'shipment_id'):
            read_batch(EMPTY + b',001,1\n', 'Jan')

    def test_bad_kg(self):
        for bad in (b'', b'-1', b'3.5', b'001', b'NaN', b'1000000000'):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'kg'):
                read_batch(EMPTY + b'T1,001,' + bad + b'\n', 'Jan')

    def test_duplicate_shipments_across_months(self):
        with self.assertRaisesRegex(ValueError, 'Repeated shipment_id'):
            render(RAW[0], RAW[1].replace(b'T05', b'T01'), RAW[2])

    def test_duplicate_shipments_within_month(self):
        with self.assertRaisesRegex(ValueError, 'Repeated shipment_id'):
            render(RAW[0] + b'T01,002,10\n', RAW[1], RAW[2])

    def test_duplicate_identical_lookup(self):
        with self.assertRaisesRegex(ValueError, 'Repeated site_id'):
            render(RAW[0], RAW[1], RAW[2] + b'001,North\n')

    def test_duplicate_conflicting_lookup(self):
        with self.assertRaisesRegex(ValueError, 'Repeated site_id'):
            render(RAW[0], RAW[1], RAW[2] + b'001,Elsewhere\n')

    def test_bad_lookup_name(self):
        with self.assertRaisesRegex(ValueError, 'site_name'):
            render(*RAW[:2], RAW[2].replace(b'North', b''))

    def test_join_keeps_identity_and_weight(self):
        input_rows = [r | {'month': m} for m, raw in zip(('Jan', 'Feb'), RAW[:2])
                      for r in rows(raw.decode())]
        columns = ('shipment_id', 'site_id', 'month', 'kg')
        values = lambda records: [tuple(r[c] for c in columns) for r in records]
        self.assertEqual(values(input_rows), values(self.joined))

    def test_unmatched_left_is_not_dropped(self):
        missing = rows(self.out['unmatched-shipments.csv'])
        self.assertEqual([r['shipment_id'] for r in missing], ['T04', 'T08'])
        self.assertEqual([r['site_name'] for r in missing], ['', ''])
        self.assertEqual({r['match_status'] for r in missing}, {'left_only'})

    def test_unused_right_is_not_a_shipment(self):
        self.assertEqual(rows(self.out['unused-sites.csv']), [{'site_id': '004', 'site_name': 'South'}])
        self.assertNotIn('004', {r['site_id'] for r in self.joined})

    def test_leading_zeros_preserved(self):
        self.assertEqual((self.joined[0]['site_id'], self.joined[0]['site_name']), ('001', 'North'))

    def test_independent_totals(self):
        x = self.lineage['totals']
        keys = ('input_rows', 'joined_rows', 'total_kg', 'matched_rows', 'matched_kg',
                'unmatched_rows', 'unmatched_kg', 'unused_lookup_rows', 'group_rows')
        self.assertEqual([x[k] for k in keys], [8, 8, 430, 6, 400, 2, 30, 1, 7])
        self.assertEqual(x['months'], {'Jan': {'rows': 4, 'kg': 250}, 'Feb': {'rows': 4, 'kg': 180}})

    def test_grouped_counts_and_sums(self):
        x = rows(self.out['totals-long.csv'])
        self.assertEqual(sum(int(r['shipment_count']) for r in x), 8)
        self.assertEqual(sum(int(r['kg']) for r in x), 430)
        jan = next(r for r in x if r['site_id'] == '001' and r['month'] == 'Jan')
        self.assertEqual((jan['shipment_count'], jan['kg']), ('2', '150'))

    def test_zero_differs_from_blank(self):
        wide = {r['site_id']: r for r in rows(self.out['totals-wide.csv'])}
        self.assertEqual((wide['002']['Feb'], wide['003']['Jan']), ('0', ''))

    def test_one_empty_month(self):
        x = render(EMPTY, RAW[1], RAW[2])
        self.assertEqual({r['Jan'] for r in rows(x['totals-wide.csv'])}, {''})

    def test_no_shipments(self):
        x = render(EMPTY, EMPTY, RAW[2])
        self.assertEqual(rows(x['joined.csv']), [])
        self.assertEqual(len(rows(x['unused-sites.csv'])), 4)
        self.assertEqual(x['totals-wide.csv'], 'site_id,Jan,Feb\n')

    def test_no_lookup(self):
        x = render(*RAW[:2], b'site_id,site_name\n')
        self.assertEqual(len(rows(x['unmatched-shipments.csv'])), 8)

    def test_all_input_hashes(self):
        self.assertEqual(self.lineage['input_sha256'], {n: sha256(b).hexdigest() for n, b in zip(NAMES, RAW)})

    def test_reference_files(self):
        self.assertEqual(set(self.out), {p.name for p in (ROOT / 'outputs').iterdir()})
        for name, content in load(DATA).items():
            self.assertEqual((ROOT / 'outputs' / name).read_bytes(), content.encode('ascii'))

    def test_cli_success_and_existing_directory_refusal(self):
        with TemporaryDirectory() as temp:
            dest = Path(temp) / 'out'
            cmd = [sys.executable, '-m', 'ship_join', str(DATA), '--out-dir', str(dest)]
            got = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(got.returncode, 0, got.stderr)
            self.assertEqual(got.stdout, self.out['report.txt'])
            self.assertEqual({p.name: p.read_bytes() for p in dest.iterdir()},
                             {k: v.encode('ascii') for k, v in self.out.items()})
            fail = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(fail.returncode, 2)
            self.assertEqual(tuple((DATA / n).read_bytes() for n in NAMES), RAW)

    def test_cli_bad_csv_does_not_create_output(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            for filename, raw in zip(NAMES, (EMPTY + b'T1,001,"1', *RAW[1:])):
                (root / filename).write_bytes(raw)
            dest = root / 'out'
            cmd = [sys.executable, '-m', 'ship_join', str(root), '--out-dir', str(dest)]
            got = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(got.returncode, 2)
            self.assertIn('Error:', got.stderr)
            self.assertFalse(dest.exists())
