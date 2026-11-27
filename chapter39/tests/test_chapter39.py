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

from split_lab.core import audit, fit, forward, load, mae, memory_predictions, partition, run, score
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
    def test_fixture_size(self):
        rows=load(DATA)
        self.assertEqual((len(rows),len({r[0] for r in rows})),(108,36))

    def test_forward_disjoint(self):
        a,b,c=forward(load(DATA))
        self.assertEqual([len(a),len(b),len(c)],[60,24,24])
        self.assertEqual([max(r[1] for r in q) for q in (a,b,c)],[20,28,36])
        self.assertTrue(all(audit(u,v)['shared_batches']==0 for u,v in ((a,b),(a,c),(b,c))))

    def test_group_disjoint(self):
        a,b,c=forward(load(DATA))
        u,v=partition(a+b,'group')
        self.assertEqual(audit(u,v)['shared_batches'],0)
        self.assertEqual((len(u),len(v)),(63,21))

    def test_row_overlap(self):
        a,b,c=forward(load(DATA))
        d=audit(*partition(a+b,'row'))
        self.assertEqual((d['shared_batches'],d['eval_rows_seen_batch']),(8,9))

    def test_seed_order(self):
        rows=load(DATA)
        for mode in ('row','group'):
            self.assertEqual(partition(rows,mode),partition(rows[::-1],mode))

    def test_memory_fallback(self):
        a=[('A',1,1,2.,6.),('A',1,2,2.,8.),('B',2,1,2.,16.)]
        self.assertEqual(memory_predictions(a,[('A',1,3,2.,7.),('C',3,1,2.,2.)]),[7.,8.])

    def test_fit_reference(self):
        train=forward(load(DATA))[0]
        model=fit(train)
        m=linregress([r[3] for r in train],[r[4] for r in train])
        self.assertAlmostEqual(model[1],m.intercept)
        self.assertAlmostEqual(model[2],m.slope)

    def test_report_independent_metrics(self):
        d=json.loads((ROOT/'outputs/report.json').read_text())
        with (ROOT/'outputs/test-predictions.csv').open(newline='') as f:
            errors=[float(r['score'])-float(r['prediction']) for r in csv.DictReader(f)]
        self.assertEqual(len(errors),24)
        self.assertAlmostEqual(sum(map(abs,errors))/24,d['forward']['test_mae'])
        self.assertAlmostEqual(sum(errors)/24,d['forward']['test_mean_signed_error'])

    def test_test_targets_do_not_affect_choice_or_diagnostic(self):
        with TemporaryDirectory() as td:
            p=Path(td)/'changed.csv'
            h,*rows=DATA.read_text().splitlines()
            parts=[r.split(',') for r in rows]
            for r in parts:
                if int(r[1])>=29: r[-1]='1000'
            p.write_text(h+'\n'+'\n'.join(','.join(r) for r in parts)+'\n')
            changed=run(p,td)
            original=json.loads((ROOT/'outputs/report.json').read_text())
            self.assertEqual(changed['diagnostic_splits'],original['diagnostic_splits'])
            self.assertEqual(changed['forward']['locked_model'],original['forward']['locked_model'])
            self.assertEqual(changed['forward']['validation'],original['forward']['validation'])
            self.assertNotEqual(changed['forward']['test_mae'],original['forward']['test_mae'])

    def test_load_duplicate(self):
        with TemporaryDirectory() as td:
            p=Path(td)/'dup.csv'
            h,r,*_=DATA.read_text().splitlines()
            p.write_text(h+'\n'+r+'\n'+r+'\n')
            with self.assertRaises(ValueError): load(p)

    def test_nonfinite_mae(self):
        with self.assertRaises(ValueError): mae([float('inf')],[1.])
