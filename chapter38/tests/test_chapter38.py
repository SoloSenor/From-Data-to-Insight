"""Check teaching files and independently verify the prediction report."""
from contextlib import redirect_stdout
from io import StringIO
import csv
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from predict_lab.core import check_features, classification, line, load, mae, run, split
import numpy as np
from scipy.stats import linregress

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/batches.csv'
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
    def test_line_reference(self):
        x,y = [1,2,3,4],[4,7,9,11]
        a,b = line(x,y)
        ref = linregress(x,y)
        self.assertAlmostEqual(a,ref.intercept)
        self.assertAlmostEqual(b,ref.slope)

    def test_constant_feature(self):
        with self.assertRaises(ValueError):
            line([5,5],[1,2])

    def test_feature_guard(self):
        self.assertEqual(check_features(['intake_index']),('intake_index',))
        for names in ([],['day'],['final_score'],['final_recheck'],['intake_index']*2):
            with self.subTest(names=names), self.assertRaises(ValueError):
                check_features(names)

    def test_temporal_boundary(self):
        a,b = split(load(DATA),26)
        self.assertEqual([r[1] for r in a],list(range(1,25)))
        self.assertEqual([r[1] for r in b],list(range(26,36)))

    def test_zero_lag(self):
        a,b = split(load(DATA),26,lag=0)
        self.assertEqual(len(a),25)
        self.assertEqual(len(b),10)

    def test_mae_validation(self):
        for y,p in [([],[]),([1],[1,2]),([float('nan')],[1]),([[2]],[[2]])]:
            with self.subTest(y=y,p=p), self.assertRaises(ValueError):
                mae(y,p)

    def test_boundary_and_recall(self):
        self.assertIsNone(classification([70],[69],70)['recall'])
        c = classification([69,70],[70,69],70)
        self.assertEqual((c['tp'],c['fn'],c['fp'],c['tn']),(0,1,1,0))

    def test_report_independent_reconstruction(self):
        from statistics import median,mean
        rows = load(DATA)
        x,y = ([r[i] for r in rows[:24]] for i in (2,3))
        ref = linregress(x,y)
        eva = rows[25:]
        p = [ref.intercept+ref.slope*r[2] for r in eva]
        d = json.loads((ROOT/'outputs/report.json').read_text())
        self.assertTrue(d['synthetic'])
        self.assertEqual(d['gap_rows'],1)
        self.assertAlmostEqual(d['mae']['linear'],mean(abs(r[3]-v) for r,v in zip(eva,p)))
        self.assertAlmostEqual(d['mae']['baseline'],mean(abs(r[3]-median(y)) for r in eva))
        self.assertEqual(d['classification']['thresholded_linear']['fn'],1)

    def test_output_rows(self):
        with (ROOT/'outputs/predictions.csv').open(newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([r['batch'] for r in rows],[f'B{i}' for i in range(26,36)])
        for r in rows:
            self.assertAlmostEqual(float(r['actual'])-float(r['linear']),float(r['error_actual_minus_linear']))

    def test_recheck_cannot_change_results(self):
        with TemporaryDirectory() as folder:
            p = Path(folder)/'modified.csv'
            h,*rows = DATA.read_text().splitlines()
            p.write_text('\n'.join([h,*[r.rsplit(',',1)[0]+',999' for r in reversed(rows)]])+'\n')
            run(p,folder)
            for n in ('report.json','predictions.csv','preview.png'):
                self.assertEqual((Path(folder)/n).read_bytes(),(ROOT/'outputs'/n).read_bytes())

    def test_duplicate_batch_rejected(self):
        with TemporaryDirectory() as folder:
            p = Path(folder)/'duplicate.csv'
            h,row,*_ = DATA.read_text().splitlines()
            p.write_text('\n'.join([h,row,row])+'\n')
            with self.assertRaises(ValueError):
                load(p)
