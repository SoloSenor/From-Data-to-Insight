"""Check teaching files and independently verify the split report."""
from contextlib import redirect_stdout
from io import StringIO
import csv
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from feature_lab.core import CANDIDATES, RAW, DERIVED, engineer, features, load, make_model, run, selected_names, split, target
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
        self.a, self.b, self.c = split(load(DATA))
        self.ref = json.loads((ROOT/'outputs/report.json').read_text())

    def rerun(self, change):
        with TemporaryDirectory() as d:
            path = Path(d)/'changed.csv'
            with DATA.open(newline='') as f:
                header, *rows = list(csv.reader(f))
            for row in rows:
                change(row)
            with path.open('w', newline='') as f:
                csv.writer(f).writerows([header,*rows])
            result = run(path,d)
            return result, (Path(d)/'test-predictions.csv').read_bytes()

    def test_partition_order_and_counts(self):
        self.assertEqual([len(self.a),len(self.b),len(self.c)],[42,15,15])
        self.assertEqual([r[1] for r in self.a+self.b+self.c],list(range(1,73)))

    def test_features_contract(self):
        self.assertEqual(features(self.a).shape,(42,len(RAW)))
        self.assertEqual(target(self.a).shape,(42,))
        self.assertTrue({'score','recheck_score','batch','day'}.isdisjoint(RAW))

    def test_engineer_hand_calculation(self):
        x = [[12,6,20,4,25],[10,8,21,5,26]]
        got = engineer(x)
        np.testing.assert_array_equal(got[:,:5],x)
        np.testing.assert_array_equal(got[:,5:],[[-.5,.25,1],[0,0,0]])

    def test_selection_matches_columns_and_rank(self):
        n = 'engineered_k3'
        m = make_model(n).fit(features(self.a),target(self.a))
        score = self.ref['k3_training_scores']
        self.assertEqual(tuple(score),RAW+DERIVED)
        self.assertEqual(set(selected_names(n,m)),set(sorted(score,key=score.get)[-3:]))
        self.assertEqual(m.named_steps['reg'].n_features_in_,3)

    def test_heldout_changes_cannot_change_choice(self):
        def change(row):
            if int(row[1])>=58:
                row[2:8] = ['90','80','70','60','50','1000']
        r,_ = self.rerun(change)
        for k in ('winner','validation_mae','k3_training_scores','selected_by_candidate'):
            self.assertEqual(r[k],self.ref[k])
        self.assertNotEqual(r['test_mae'],self.ref['test_mae'])

    def test_validation_label_changes_cannot_refit_selector(self):
        def change(row):
            if 43<=int(row[1])<58:
                row[-2] = '1000'
        r,_ = self.rerun(change)
        self.assertEqual(r['k3_training_scores'],self.ref['k3_training_scores'])
        self.assertEqual(r['selected_by_candidate'],self.ref['selected_by_candidate'])
        self.assertNotEqual(r['validation_mae'],self.ref['validation_mae'])

    def test_recheck_is_ignored_in_all_windows(self):
        def change(row):
            row[-1] = 'post-decision-only'
        r,p = self.rerun(change)
        self.assertEqual(r,self.ref)
        self.assertEqual(p,(ROOT/'outputs/test-predictions.csv').read_bytes())

    def test_validation_report_recomputed(self):
        mae = {}
        for n in CANDIDATES:
            m = make_model(n).fit(features(self.a),target(self.a))
            mae[n] = float(np.abs(target(self.b)-m.predict(features(self.b))).mean())
            self.assertAlmostEqual(mae[n],self.ref['validation_mae'][n])
        self.assertEqual(min(mae,key=mae.get),self.ref['winner'])

    def test_locked_predictions_and_metrics(self):
        m = make_model(self.ref['winner']).fit(features(self.a),target(self.a))
        with (ROOT/'outputs/test-predictions.csv').open(newline='') as f:
            p = list(csv.DictReader(f))
        self.assertEqual([r['batch'] for r in p],[r[0] for r in self.c])
        y = target(self.c)
        pred = np.array([float(r['prediction']) for r in p])
        np.testing.assert_allclose(pred,m.predict(features(self.c)))
        self.assertAlmostEqual(np.abs(y-pred).mean(),self.ref['test_mae'])
        self.assertAlmostEqual(np.abs(y-np.median(target(self.a))).mean(),self.ref['test_baseline_mae'])
        self.assertFalse(self.ref['refit_after_validation'])

    def test_invalid_schema_and_numeric_rejected(self):
        h,r,*_ = DATA.read_text().splitlines()
        fields = r.split(',')
        fields[2] = 'nan'
        with TemporaryDirectory() as d:
            p = Path(d)/'bad.csv'
            for text in ('unknown\n',h+'\n'+','.join(fields)+'\n',h+'\n'+r+'\n'+r+'\n'):
                p.write_text(text)
                with self.assertRaises(ValueError):
                    load(p)

    def test_invalid_windows_and_shape(self):
        for limits in ((58,43),(1,58),(43,100)):
            with self.assertRaises(ValueError):
                split(load(DATA),*limits)
        with self.assertRaises(ValueError):
            engineer([[10,8]])


