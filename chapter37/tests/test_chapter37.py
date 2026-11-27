"""Check teaching files and independently verify the relationship report."""
from contextlib import redirect_stdout
from io import StringIO
import csv
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from relation_lab.core import correlation, fit, load, run, vif
import numpy as np
from scipy.stats import linregress, spearmanr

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
    def test_pearson_scipy(self):
        x,y = [1,1,3,4,8],[1,2,9,4,6]
        self.assertAlmostEqual(correlation(x,y),linregress(x,y).rvalue)

    def test_spearman_ties(self):
        x,y = [1,1,3,4,8],[1,2,9,4,4]
        self.assertAlmostEqual(correlation(x,y,'spearman'),spearmanr(x,y).statistic)

    def test_undefined_correlation(self):
        for x,y,m in [([1,1],[2,3],'pearson'),([1],[2,3],'pearson'),([1,2],[2,3],'bad')]:
            with self.subTest(x=x,m=m), self.assertRaises(ValueError):
                correlation(x,y,m)

    def test_pooled_against_scipy(self):
        rows = load(DATA)
        x,y = np.array([q[2:] for q in rows]).T
        p = json.loads((ROOT/'outputs/report.json').read_text())
        ref = linregress(x-x.mean(),y)
        np.testing.assert_allclose(p['pooled_beta'],[ref.intercept,ref.slope])
        self.assertAlmostEqual(ref.slope,1.5)

    def test_adjusted_closed_form(self):
        p = json.loads((ROOT/'outputs/report.json').read_text())
        np.testing.assert_allclose(p['adjusted_beta'],[61,-2,28])
        self.assertEqual(p['observed_overlap'],[14,16])
        self.assertTrue(p['synthetic'])
        self.assertAlmostEqual(p['sse']['adjusted'],8.)
        self.assertAlmostEqual(p['sse']['pooled'],1380.)
        for v in p['groups'].values():
            self.assertAlmostEqual(v['slope'],-2.)

    def test_normal_equations(self):
        x = np.array([[1,0],[1,1],[1,3],[1,7]])
        m = fit(x,[1,5,2,3])
        np.testing.assert_allclose(x.T@m['residual'],[0,0],atol=1e-12)
        np.testing.assert_allclose(m['hat'],np.diag(x@np.linalg.pinv(x)))

    def test_cook_against_deleted_fit(self):
        x = np.array([[1,0],[1,1],[1,3],[1,7]])
        y = np.array([1,5,2,3])
        m = fit(x,y)
        for i,d in enumerate(m['cook']):
            held = np.arange(len(x)) != i
            delta = x@fit(x[held],y[held])['beta']-m['fitted']
            self.assertAlmostEqual(d,float(delta@delta)/m['sse'])

    def test_vif(self):
        self.assertTrue(all(math.isinf(x) for x in vif([[1,2],[2,4],[3,6]])))
        np.testing.assert_allclose(vif([[1,0],[2,1],[3,1],[4,0]]),[1,1])
        self.assertEqual(vif([[1],[2],[3]]),[1.])

    def test_bad_rows(self):
        header = 'batch,line,setting,score\n'
        for rows in ('1,A,2,nan','1,C,2,3','1,A,2,3\n1,B,2,3','1,A,2,3,4'):
            with self.subTest(rows=rows), TemporaryDirectory() as d:
                p = Path(d)/'x.csv'
                p.write_text(header+rows+'\n')
                with self.assertRaises(ValueError):
                    load(p)

    def test_diagnostics(self):
        with (ROOT/'outputs/diagnostics.csv').open(newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),14)
        self.assertAlmostEqual(sum(float(r['leverage']) for r in rows),3.)
        for r in rows:
            self.assertAlmostEqual(float(r['score'])-float(r['fitted']),float(r['residual']))

    def test_reordered_source_same_artifacts(self):
        with TemporaryDirectory() as d:
            p = Path(d)/'reordered.csv'
            h,*rows = DATA.read_text().splitlines()
            p.write_text('\n'.join([h,*reversed(rows)])+'\n')
            run(p,d)
            for key in ('report.json','diagnostics.csv','preview.png'):
                self.assertEqual((Path(d)/key).read_bytes(),(ROOT/'outputs'/key).read_bytes())
