"""Check teaching files and independently verify the split report."""
from contextlib import redirect_stdout
from io import StringIO
import csv
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from pipeline_lab.core import audit, features, fit, load, number, run, split, target
import numpy as np
from statistics import median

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
    def setUp(self):
        self.train, self.val, self.test = split(load(DATA))

    def test_temporal_contract(self):
        self.assertEqual([len(self.train),len(self.val),len(self.test)],[24,8,10])
        self.assertEqual([r[1] for r in self.train+self.val+self.test],list(range(1,43)))

    def test_learned_medians_and_scale(self):
        observed = audit(self.train,fit(self.train))
        for column in (0,1):
            x = features(self.train)[:,column].astype(float)
            med = median(x[np.isfinite(x)])
            self.assertEqual(med,observed['learned_medians'][column])
            expected = np.mean([v if np.isfinite(v) else med for v in x])
            self.assertAlmostEqual(expected,observed['learned_scale_means'][column])

    def test_unknown_and_missing_separate(self):
        m = fit(self.train)
        stats = audit(self.test,m)
        self.assertEqual((stats['category_unseen'],stats['category_missing']),(3,1))
        cat = m.named_steps['pre'].named_transformers_['cat']
        np.testing.assert_array_equal(cat.transform([['C'],[np.nan]]),[[0.,0.],[1.,0.]])

    def test_evaluation_does_not_mutate_preprocessor(self):
        m = fit(self.train)
        before = audit(self.train,m)
        m.predict(features(self.val))
        m.predict(features(self.test))
        self.assertEqual(before,audit(self.train,m))

    def test_test_changes_do_not_reach_validation(self):
        with TemporaryDirectory() as d:
            p = Path(d)/'altered.csv'
            with DATA.open(newline='') as f:
                header,*records = list(csv.reader(f))
            for r in records:
                if int(r[1])>=33:
                    r[2:] = ['9999','9999','D','1000']
            with p.open('w',newline='') as f:
                csv.writer(f).writerows([header,*records])
            altered = run(p,d)
        normal = json.loads((ROOT/'outputs/report.json').read_text())
        for key in ('train','validation','selected_alpha','baseline'):
            self.assertEqual(altered[key],normal[key])
        self.assertEqual({str(a):v for a,v in altered['validation_mae'].items()},normal['validation_mae'])
        self.assertNotEqual(altered['test_mae'],normal['test_mae'])

    def test_validation_shift_does_not_refit(self):
        with TemporaryDirectory() as d:
            p = Path(d)/'altered.csv'
            with DATA.open(newline='') as f:
                header,*records = list(csv.reader(f))
            for r in records:
                if 25<=int(r[1])<33:
                    r[2:5] = ['900','900','VAL_ONLY']
            with p.open('w',newline='') as f:
                csv.writer(f).writerows([header,*records])
            altered = run(p,d)
        expected = audit(self.train,fit(self.train,altered['selected_alpha']))
        self.assertEqual(altered['train'],expected)
        self.assertFalse(altered['refit_after_validation'])

    def test_report_recomputed(self):
        r = json.loads((ROOT/'outputs/report.json').read_text())
        with (ROOT/'outputs/test-predictions.csv').open(newline='') as f:
            out = list(csv.DictReader(f))
        self.assertEqual([x['batch'] for x in out],[t[0] for t in self.test])
        self.assertAlmostEqual(r['test_mae'],sum(abs(float(x['actual'])-float(x['prediction'])) for x in out)/len(out))
        b = median(target(self.train))
        self.assertAlmostEqual(r['test_baseline_mae'],sum(abs(y-b) for y in target(self.test))/len(self.test))

    def test_selection_and_locked_predictions(self):
        r = json.loads((ROOT/'outputs/report.json').read_text())
        scores = {}
        for a in (1.,10.):
            m = fit(self.train,a)
            y = m.predict(features(self.val))
            scores[a] = np.mean(np.abs(y-target(self.val)))
            self.assertAlmostEqual(scores[a],r['validation_mae'][str(a)])
        best = min(scores,key=scores.get)
        self.assertEqual(best,r['selected_alpha'])
        with (ROOT/'outputs/test-predictions.csv').open(newline='') as f:
            got = [float(x['prediction']) for x in csv.DictReader(f)]
        np.testing.assert_allclose(got,fit(self.train,best).predict(features(self.test)))

    def test_empty_training_column_rejected(self):
        for col in (2,3,4):
            new = [r[:col]+(np.nan,)+r[col+1:] for r in self.train]
            with self.assertRaisesRegex(ValueError,'no observed values'):
                fit(new)

    def test_invalid_csv_rejected(self):
        h,r,*_ = DATA.read_text().splitlines()
        with TemporaryDirectory() as d:
            p = Path(d)/'bad.csv'
            for bad in (r+',extra',r.rsplit(',',1)[0],r+'\n'+r):
                p.write_text(h+'\n'+bad+'\n')
                with self.assertRaises(ValueError):
                    load(p)

    def test_invalid_numbers_and_splits(self):
        self.assertTrue(math.isnan(number('')))
        for value in ('NaN','inf','bad'):
            with self.assertRaises(ValueError):
                number(value)
        for bounds in ((33,25),(1,33),(25,100)):
            with self.assertRaises(ValueError):
                split(load(DATA),*bounds)


