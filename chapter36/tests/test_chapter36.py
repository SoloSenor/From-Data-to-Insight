"""Check teaching files and independently verify the A/B report."""
from contextlib import redirect_stdout
from io import StringIO
import csv
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ab_lab.core import decision, load_plan, load_rows, n_per_arm, risk_diff, run, wilson

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/outcomes.csv'
PLAN = ROOT / 'data/plan.json'
CFG = load_plan(PLAN)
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
    def test_wilson_known(self):
        lo, hi = wilson(0, 50)
        self.assertAlmostEqual(lo, 0.)
        self.assertAlmostEqual(hi, .0713475991)

    def test_risk_diff_known(self):
        for got, expected in zip(risk_diff(400,2000,520,2000), (.06,.0339398673,.0859648641)):
            self.assertAlmostEqual(got, expected)

    def test_reversing_groups(self):
        d,lo,hi = risk_diff(6,11,8,15)
        for got, expected in zip(risk_diff(8,15,6,11),(-d,-hi,-lo)):
            self.assertAlmostEqual(got,expected)

    def test_planning(self):
        self.assertEqual(n_per_arm(.2,.24),1683)
        self.assertEqual(n_per_arm(.2,.22),6510)
        self.assertGreater(n_per_arm(.2,.24,power=.9),1683)

    def test_invalid_statistical_inputs(self):
        for method, args in [(wilson,(True,10)), (wilson,(1,0)), (n_per_arm,(.2,.2))]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                method(*args)

    def test_decision_boundaries(self):
        self.assertEqual(decision(True,.001,.02,.01,CFG),'hold')
        self.assertEqual(decision(True,.001,.021,.01,CFG),'review_rollout')
        self.assertEqual(decision(True,.0009,.05,.001,CFG),'audit_or_wait')
        self.assertEqual(decision(False,.9,.05,.001,CFG),'audit_or_wait')

    def test_bad_rows(self):
        header = 'unit,arm,start_day,converted,complaint\n'
        for row in ('x,A,3,1,0\nx,B,4,1,0', 'x,A,3,,0', 'x,C,3,1,0',
                    'x,A,15,1,0','x,A,2,0,0,1'):
            with self.subTest(row=row), TemporaryDirectory() as d:
                p = Path(d)/'x.csv'
                p.write_text(header+row+'\n')
                with self.assertRaises(ValueError):
                    load_rows(p,14)

    def test_premature_snapshot(self):
        with TemporaryDirectory() as d:
            p = Path(d)/'plan.json'
            p.write_text(json.dumps(dict(CFG,snapshot_day=20)))
            with self.assertRaisesRegex(ValueError,'follow-up'):
                run(DATA,p,d)

    def test_report(self):
        p = ROOT/'outputs'/'report.json'
        r = json.loads(p.read_text())
        self.assertTrue(r['synthetic'])
        self.assertEqual(r['counts'], {'A':[2000,400,80], 'B':[2000,520,130]})
        self.assertEqual(r['decision'],'hold')
        self.assertAlmostEqual(r['detected_srm_p'],1.)
        self.assertAlmostEqual(r['metrics']['complaint']['diff'],.025)
        self.assertGreater(r['metrics']['complaint']['low'],CFG['max_harm'])
        self.assertAlmostEqual(r['sensitivity_not_a_ci']['point'],.08)
        self.assertLess(r['sensitivity_not_a_ci']['lower_endpoint_scenario'],0.)

    def test_csv(self):
        out = ROOT/'outputs'
        ref = json.loads((out/'report.json').read_text())['metrics']
        with (out/'comparison.csv').open(newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual({r['metric']: {k:float(v) for k,v in r.items() if k!='metric'}
                          for r in rows},ref)

    def test_reproducibility_from_reordered_rows(self):
        with TemporaryDirectory() as d:
            p = Path(d)/'reorder.csv'
            head,*rows = DATA.read_text().splitlines()
            p.write_text('\n'.join([head,*reversed(rows)])+'\n')
            run(p,PLAN,d)
            for n in ('report.json','comparison.csv','preview.png'):
                self.assertEqual((Path(d)/n).read_bytes(),(ROOT/'outputs'/n).read_bytes())
