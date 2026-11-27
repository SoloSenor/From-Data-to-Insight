"""Check teaching files and independently verify the study design report."""
from contextlib import redirect_stdout
from io import StringIO
import csv
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from design_lab.core import difference, load, audit, run

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'data/observational.csv'
TRIAL = ROOT / 'data/trial.csv'
CATALOG = json.loads((ROOT / 'examples/catalog.json').read_text())


def execute(code):
    out = StringIO()
    kind = None
    try:
        with redirect_stdout(out):
            exec(compile(code, '<teaching>', 'exec'), {'__name__': '__main__'})
    except Exception as exc:
        kind = type(exc).__name__
    return out.getvalue(), kind


def teaching_case(row):
    def check(self):
        code = (ROOT / row['file']).read_text()
        self.assertTrue(code.isascii() and row['stdout'].isascii())
        self.assertEqual(execute(code), (row['stdout'], row['exception']))
        if 'corrected_source' in row:
            self.assertTrue(row['corrected_source'].isascii())
            self.assertEqual(execute(row['corrected_source']), (row['correct_stdout'], None))
    return check


class Teaching(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        old_cwd = Path.cwd()
        os.chdir(ROOT)
        cls.addClassCleanup(os.chdir, old_cwd)


for group, rows in CATALOG.items():
    for row in rows:
        setattr(Teaching, f"test_{group}_{row['id']}", teaching_case(row))


class Project(unittest.TestCase):
    def test_direction(self):
        self.assertEqual(difference([1, 3], [2, 6]), 2)

    def test_empty_arm(self):
        with self.assertRaises(ValueError):
            difference([1], [])

    def test_simpson_reversal(self):
        r = audit(load(OBS))
        self.assertEqual(r['crude_unit_difference'], -10)
        self.assertEqual(r['equal_block_difference'], 2)
        self.assertEqual([x['difference'] for x in r['blocks']], [2, 2])

    def test_paired_design(self):
        r = audit(load(TRIAL))
        self.assertEqual((r['units'], r['readings'], len(r['blocks'])), (12, 30, 6))
        self.assertEqual([x['difference'] for x in r['blocks']], [1, 1, 3, 3, 1, 3])
        self.assertEqual(r['equal_block_difference'], r['crude_unit_difference'])

    def test_reading_weights(self):
        r = audit(load(TRIAL))
        self.assertEqual((r['naive_reading_difference'], r['crude_unit_difference']), (1, 2))

    def test_missing_overlap(self):
        u = {'a': ('H', 'treated', {'1': 7}), 'b': ('L', 'control', {'2': 3})}
        self.assertIsNone(audit(u)['equal_block_difference'])

    def test_validation(self):
        header = 'block,unit,reading,arm,score\n'
        row = 'P,A,1,control,4\n'
        with TemporaryDirectory() as d:
            p = Path(d)/'x.csv'
            for raw in ('wrong\n'+row, header, header+row*2, header+row.replace('4','nan'),
                        header+row.replace('control','other'), header+'P,A,1,control\n',
                        header+row+'P,A,2,treated,5\n', header+row+'Q,A,2,control,5\n'):
                with self.subTest(raw=raw), self.assertRaises(ValueError):
                    p.write_text(raw)
                    load(p)

    def test_reject_invalid_trial_balance(self):
        with TemporaryDirectory() as d, self.assertRaisesRegex(ValueError, 'exactly one'):
            run(OBS, OBS, d)

    def test_reject_single_pair(self):
        with TemporaryDirectory() as d:
            p = Path(d)/'x.csv'
            p.write_text('block,unit,reading,arm,score\nP,A,1,control,5\nP,B,2,treated,9\n')
            with self.assertRaisesRegex(ValueError, 'at least two'):
                run(OBS, p, d)

    def test_csv_json_agreement(self):
        out = ROOT/'outputs'
        r = json.loads((out/'report.json').read_text())
        with (out/'block-comparison.csv').open(newline='') as f:
            data = list(csv.DictReader(f))
        items = [('observational', r['observational']), ('blocked_demo', r['randomized_block_demo'])]
        expected = [dict(design=k, **{i:str(v) for i,v in b.items()}) for k,a in items for b in a['blocks']]
        self.assertEqual(data, expected)

    def test_order_invariance_and_artifacts(self):
        with TemporaryDirectory() as d:
            out = Path(d)
            csvs = []
            for file in (OBS, TRIAL):
                header, *rows = file.read_bytes().splitlines()
                copy = out/file.name
                copy.write_bytes(b'\n'.join([header, *reversed(rows)])+b'\n')
                csvs.append(copy)
            run(*csvs, out/'report')
            for n in ('report.json','block-comparison.csv','preview.png'):
                self.assertEqual((out/'report'/n).read_bytes(), (ROOT/'outputs'/n).read_bytes())

    def test_measurement_aggregation(self):
        u = {'x': ('P', 'control', {'1': 2, '2': 10}), 'y': ('P', 'treated', {'3': 8})}
        self.assertEqual(audit(u)['equal_block_difference'], 2)
