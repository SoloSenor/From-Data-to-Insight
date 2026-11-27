"""Chapter 42 teaching and temporal isolation checks."""
from contextlib import redirect_stdout
import csv
from io import StringIO
import json
import os
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from tuning_lab.core import ALPHAS, features, folds, interaction, load, make_model, partition, run, target, tune

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/batches.csv'
CATALOG = json.loads((ROOT / 'examples/catalog.json').read_text(encoding='ascii'))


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
        code = (ROOT / row['file']).read_text(encoding='ascii')
        self.assertTrue(row['stdout'].isascii())
        self.assertEqual(execute(code), (row['stdout'], row['exception']))
        if 'corrected_source' in row:
            self.assertTrue(row['corrected_source'].isascii())
            self.assertEqual(execute(row['corrected_source']), (row['correct_stdout'], None))
    return check


class Teaching(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        old = Path.cwd()
        os.chdir(ROOT)
        cls.addClassCleanup(os.chdir, old)


for group, rows in CATALOG.items():
    for row in rows:
        setattr(Teaching, f"test_{group}_{row['id']}", teaching_case(row))


class Project(unittest.TestCase):
    def setUp(self):
        self.dev, self.gap, self.test = partition(load(DATA))
        self.ref = json.loads((ROOT / 'outputs/report.json').read_text(encoding='ascii'))

    def rerun(self, change):
        with TemporaryDirectory() as d:
            path = Path(d) / 'changed.csv'
            with DATA.open(encoding='ascii', newline='') as f:
                header, *rows = list(csv.reader(f))
            for row in rows:
                change(row)
            with path.open('w', encoding='ascii', newline='') as f:
                csv.writer(f).writerows([header, *rows])
            result = run(path, d)
            return result, (Path(d) / 'test-predictions.csv').read_bytes()

    def test_partition_coverage(self):
        self.assertEqual([[r[1] for r in q] for q in (self.dev,self.gap,self.test)],
                         [list(range(1,79)),[79,80],list(range(81,97))])
        self.assertLess(max(r[5] for r in self.dev),self.test[0][1])
        self.assertGreaterEqual(min(r[5] for r in self.gap),self.test[0][1])

    def test_exact_fold_boundaries(self):
        got = [(tr[0]+1,tr[-1]+1,va[0]+1,va[-1]+1) for tr,va in folds().split(self.dev)]
        self.assertEqual(got,[(1,28,31,42),(1,40,43,54),(1,52,55,66),(1,64,67,78)])

    def test_fold_label_cutoffs(self):
        for tr,va in folds().split(self.dev):
            self.assertLess(max(self.dev[i][5] for i in tr),self.dev[va[0]][1])
            self.assertEqual(int(va[0]-tr[-1]-1),2)

    def test_fold_label_guard_raises_at_equality(self):
        changed = self.dev.copy()
        changed[27] = (*changed[27][:-1],31)
        with self.assertRaisesRegex(ValueError,'unavailable'):
            tune(changed)

    def test_valid_features_and_interaction(self):
        np.testing.assert_array_equal(features(self.dev)[0],self.dev[0][2:4])
        self.assertEqual(features(self.dev).shape,(78,2))
        np.testing.assert_array_equal(interaction(np.array([[10,8],[14,6]])),[[10,8,0],[14,6,-1]])

    def test_all_grid_errors_by_manual_loop(self):
        x,y = features(self.dev),target(self.dev)
        means = {}
        for candidate in self.ref['candidates']:
            a = candidate['alpha']
            errors = []
            for (tr,va), audit in zip(folds().split(x), self.ref['validation_folds']):
                model = make_model(a).fit(x[tr],y[tr])
                errors.append(np.abs(y[va]-model.predict(x[va])).mean())
                self.assertAlmostEqual(np.abs(y[va]-median(y[tr])).mean(),audit['baseline_mae'])
            np.testing.assert_allclose(errors,candidate['fold_mae'])
            self.assertAlmostEqual(np.mean(errors),candidate['mean_mae'])
            self.assertAlmostEqual(np.std(errors),candidate['std_mae'])
            means[a] = np.mean(errors)
        self.assertEqual(tuple(means),ALPHAS)
        self.assertEqual(min(means,key=means.get),self.ref['selected_alpha'])
        self.assertEqual(sorted(means,key=means.get),
                         [c['alpha'] for c in sorted(self.ref['candidates'],key=lambda c:c['rank'])])

    def test_test_rows_do_not_change_selection_or_fit(self):
        def change(row):
            if int(row[1])>=81:
                row[2:5] = ['17','3','190']
        got,_ = self.rerun(change)
        for k in ('selected_alpha','candidates','validation_folds','final_fit_rows','final_scale_means','baseline'):
            self.assertEqual(got[k],self.ref[k])
        self.assertNotEqual(got['test_mae'],self.ref['test_mae'])

    def test_gap_rows_do_not_change_report_or_predictions(self):
        def change(row):
            if int(row[1]) in (79,80):
                row[2:5] = ['17','3','190']
        got,pred = self.rerun(change)
        self.assertEqual(got,self.ref)
        self.assertEqual(pred,(ROOT / 'outputs/test-predictions.csv').read_bytes())

    def test_final_predictions_and_metrics(self):
        x,y = features(self.dev),target(self.dev)
        m = make_model(self.ref['selected_alpha']).fit(x,y)
        self.assertEqual(self.ref['final_fit_rows'],len(x))
        np.testing.assert_allclose(m.named_steps['scale'].mean_,interaction(x).mean(axis=0))
        np.testing.assert_allclose(m.named_steps['scale'].mean_,self.ref['final_scale_means'])
        with (ROOT / 'outputs/test-predictions.csv').open(encoding='ascii',newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([(r['batch'],int(r['day'])) for r in rows],[r[:2] for r in self.test])
        obs,pred,err = np.array([[float(r[k]) for r in rows] for k in ('observed','prediction','observed_minus_prediction')])
        np.testing.assert_allclose(obs,target(self.test))
        np.testing.assert_allclose(pred,m.predict(features(self.test)))
        np.testing.assert_allclose(err,obs-pred)
        self.assertAlmostEqual(np.abs(err).mean(),self.ref['test_mae'])
        self.assertAlmostEqual(np.abs(obs-median(y)).mean(),self.ref['test_baseline_mae'])

    def test_sorted_input(self):
        header,*rows = DATA.read_text(encoding='ascii').splitlines()
        with TemporaryDirectory() as d:
            p = Path(d) / 'reverse.csv'
            p.write_text('\n'.join([header,*reversed(rows)])+'\n', encoding='ascii')
            self.assertEqual(load(p),load(DATA))

    def test_invalid_file_cases(self):
        header,first,second,*_ = DATA.read_text(encoding='ascii').splitlines()
        row = first.split(',')
        cases = ['wrong\n',header+'\n',f'{header}\n{first},extra\n',f'{header}\n{second}\n',
                 f'{header}\n{first}\n{first}\n']
        for index,value in ((2,'nan'),(5,'2'),(0,'')):
            changed = row.copy()
            changed[index] = value
            cases.append(header+'\n'+','.join(changed)+'\n')
        with TemporaryDirectory() as d:
            p = Path(d) / 'invalid.csv'
            for text in cases:
                with self.subTest(text=text):
                    p.write_text(text,encoding='ascii')
                    with self.assertRaises(ValueError):
                        load(p)
