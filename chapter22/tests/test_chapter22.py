from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from openpyxl import load_workbook
import pandas as pd
import pyarrow.parquet as pq

from format_audit.core import INPUTS, build, read_batches, read_metadata, read_samples


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
IDS = ['001', '002', '003', '004', '005']


class ContractTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def csv(self, data):
        path = self.tmp / 'input.csv'
        path.write_bytes(data)
        return path

    def json(self, obj):
        path = self.tmp / 'input.json'
        path.write_text(json.dumps(obj), encoding='utf-8')
        return path

    def workbook(self, modify):
        w = load_workbook(DATA / 'metadata.xlsx')
        modify(w)
        path = self.tmp / 'input.xlsx'
        try:
            w.save(path)
        finally:
            w.close()
        return path

    def test_csv_nullable_exact_and_chunk_invariant(self):
        expected = pd.DataFrame({'batch_id': pd.array(IDS, dtype='string'),
                                 'mass_10g': pd.array([1250, 0, None, 750, 325],
                                                      dtype='Int64')})
        for n in (1, 2, 100):
            with self.subTest(chunksize=n):
                pd.testing.assert_frame_equal(read_batches(DATA / 'batches.csv', n),
                                              expected, check_exact=True)

    def test_utf8_bom_and_crlf(self):
        p = self.csv(b'\xef\xbb\xbfbatch_id;mass_kg\r\n001;1,00\r\n')
        self.assertEqual(read_batches(p).at[0, 'mass_10g'], 100)

    def test_csv_incorrect_encoding(self):
        with self.assertRaises(UnicodeDecodeError):
            read_batches(self.csv(b'batch_id;mass_kg\n001;\xff\n'))

    def test_csv_rejections(self):
        header = b'batch_id;mass_kg\n'
        cases = [(b'batch_id,mass_kg\n001,1\n', 'header'),
                 (header, 'Empty'), (header + b'001\n', 'Ragged'),
                 (header + b'001;1,00;extra\n', 'Ragged'),
                 (header + b'001;"1,00\n', 'Malformed'),
                 (header + b'1;1,00\n', 'ID'),
                 (header + b'001;1,00\n001;2,00\n', 'Duplicate'),
                 (header + b'001;1.00\n', 'mass'),
                 (header + b'001;1,0\n', 'mass'),
                 (header + b'001;-1,00\n', 'mass'),
                 (header + b'001;NA\n', 'mass')]
        for raw, message in cases:
            with self.subTest(raw=raw), self.assertRaisesRegex(ValueError, message):
                read_batches(self.csv(raw), chunksize=1)

    def test_excel_text_and_units(self):
        x = read_metadata(DATA / 'metadata.xlsx')
        self.assertEqual(x['batch_id'].tolist(), IDS)
        self.assertEqual(x['line'].tolist(), ['L1', 'L1', 'L2', 'L2', 'L1'])

    def test_excel_numeric_display_does_not_make_text(self):
        def mutate(w):
            w['batches']['A2'] = 1
            w['batches']['A2'].number_format = '000'
        with self.assertRaisesRegex(ValueError, 'Excel batch ID'):
            read_metadata(self.workbook(mutate))

    def test_excel_rejections(self):
        cases = [(lambda w: w.create_sheet('unexpected'), 'sheets'),
                 (lambda w: w['batches'].__setitem__('B2', '=1+1'), 'Formulas'),
                 (lambda w: w['schema'].__setitem__('B2', 'g'), 'schema'),
                 (lambda w: w['batches'].__setitem__('B1', 'station'), 'header'),
                 (lambda w: w['batches'].__setitem__('B2', 'L3'), 'production line'),
                 (lambda w: w['batches'].__setitem__('A2', '002'), 'Duplicate')]
        for modify, message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                read_metadata(self.workbook(modify))

    def test_json_nullable_and_zero(self):
        x = read_samples(DATA / 'samples.json', IDS)
        self.assertEqual(x['batch_id'].tolist(), ['001', '001', '002', '004', '005'])
        self.assertEqual(str(x['iron_pct'].dtype), 'Float64')
        self.assertEqual(x['iron_pct'].isna().tolist(), [False, False, False, True, False])
        self.assertEqual(x.at[2, 'iron_pct'], 0)
        self.assertFalse(x.duplicated(['batch_id', 'sample_id']).any())

    def test_json_empty_children_preserve_schema(self):
        p = self.json({'batches': [{'batch_id': '001', 'samples': []}]})
        x = read_samples(p, ['001'])
        self.assertEqual(x.shape, (0, 3))
        self.assertEqual(x.dtypes.astype(str).tolist(), ['string', 'string', 'Float64'])

    def test_json_bad_fields_and_types(self):
        for value in (True, '66.1', 101, -1, [1], float('nan'), float('inf')):
            sample = {'sample_id': 'S1', 'iron_pct': value}
            p = self.json({'batches': [{'batch_id': '001', 'samples': [sample]}]})
            with self.subTest(value=value), self.assertRaises(ValueError):
                read_samples(p, ['001'])
        for sample in ({'sample_id': 'S1'}, {'sample_id': 'S0', 'iron_pct': 42}):
            p = self.json({'batches': [{'batch_id': '001', 'samples': [sample]}]})
            with self.subTest(sample=sample), self.assertRaises(ValueError):
                read_samples(p, ['001'])

    def test_json_duplicate_keys_and_bad_envelopes(self):
        p = self.tmp / 'input.json'
        for text in ('{"batches":[],"batches":[]}', '[]', '{"batches":{}}',
                     '{"batches":[{"batch_id":"001","samples":null}]}'):
            p.write_text(text, encoding='utf-8')
            with self.subTest(text=text), self.assertRaises(ValueError):
                read_samples(p, [])

    def test_json_duplicate_child_and_parent(self):
        child = {'sample_id': 'S1', 'iron_pct': 1}
        parent = {'batch_id': '001', 'samples': [child]}
        p = self.json({'batches': [parent, parent]})
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON batch ID'):
            read_samples(p, ['001'])
        parent['samples'].append(child)
        p = self.json({'batches': [parent]})
        with self.assertRaisesRegex(ValueError, 'Duplicate sample ID'):
            read_samples(p, ['001'])

    def test_reject_json_parent_mismatch(self):
        with self.assertRaisesRegex(ValueError, 'set differs'):
            read_samples(DATA / 'samples.json', ['001'])

    def test_end_to_end_and_reference(self):
        out = self.tmp / 'out'
        trace = build(DATA, out)
        self.assertEqual(set(p.name for p in out.iterdir()),
                         {'batches.parquet', 'samples.parquet', 'batches.csv',
                          'samples.csv', 'lineage.json'})
        self.assertEqual({k: trace[k] for k in trace if k != 'input_sha256'},
                         dict(batch_rows=5, sample_rows=5, measured_rows=4,
                              known_mass_10g=2325, mass_missing_rows=1))
        for name in INPUTS:
            self.assertEqual(trace['input_sha256'][name],
                             sha256((DATA / name).read_bytes()).hexdigest())
        for name in ('batches', 'samples'):
            path = out / (name + '.parquet')
            pd.testing.assert_frame_equal(pd.read_parquet(path),
                                          pd.read_parquet(ROOT / 'outputs' / path.name),
                                          check_exact=True)
        for name in ('batches.csv', 'samples.csv', 'lineage.json'):
            self.assertEqual((out / name).read_bytes(), (ROOT / 'outputs' / name).read_bytes())
        frame = pd.read_parquet(out / 'batches.parquet').set_index('batch_id')
        self.assertEqual(frame.index.tolist(), IDS)
        self.assertEqual(frame.loc['002', 'mass_10g'], 0)
        self.assertTrue(pd.isna(frame.loc['003', 'mass_10g']))
        self.assertEqual(frame.loc['003', 'sample_rows'], 0)
        self.assertEqual(frame.loc['004', 'sample_rows'], 1)
        self.assertEqual(frame.loc['004', 'measured_rows'], 0)
        self.assertEqual(frame.loc['001', 'mean_iron_pct'], 67)
        self.assertEqual(str(pq.read_schema(out / 'batches.parquet').field('mass_10g').type), 'int64')

    def test_all_mass_missing_not_reported_as_zero(self):
        d = self.tmp / 'data'
        shutil.copytree(DATA, d)
        (d / 'batches.csv').write_text('batch_id;mass_kg\n' +
                                      ''.join(f'{i};\n' for i in IDS), encoding='ascii')
        self.assertIsNone(build(d, self.tmp / 'out')['known_mass_10g'])

    def test_failure_does_not_overwrite_existing_destination(self):
        path = self.tmp / 'sentinel'
        path.write_text('keep', encoding='ascii')
        with self.assertRaises(FileExistsError):
            build(DATA, self.tmp)
        self.assertEqual(path.read_text(), 'keep')
        self.assertEqual(list(self.tmp.iterdir()), [path])

    def test_excel_batch_set_mismatch_stops_before_write(self):
        d = self.tmp / 'data'
        shutil.copytree(DATA, d)
        mod = self.workbook(lambda w: w['batches'].__setitem__('A2', '099'))
        shutil.copyfile(mod, d / 'metadata.xlsx')
        out = self.tmp / 'out'
        with self.assertRaisesRegex(ValueError, 'Excel batch set differs'):
            build(d, out)
        self.assertFalse(out.exists())


class TeachingTests(unittest.TestCase):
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
