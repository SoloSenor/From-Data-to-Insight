"""Check teaching files and independently verify the comparison report."""
from contextlib import redirect_stdout
from io import StringIO
import csv
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from compare_lab.core import analyze, counts, holm, run
from scipy.stats import ttest_rel

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/scenarios.json'
SPECS = json.loads(DATA.read_text())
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
    def test_dispatch(self):
        actual = {k: analyze(s)['method'] for k,s in SPECS.items()}
        self.assertEqual(actual, dict(binary='fisher_exact', independent='welch_t',
                                      multiple='one_way_anova', paired='paired_t'))

    def test_independent_effect(self):
        r = analyze(SPECS['independent'])
        self.assertAlmostEqual(r['effect'], 38/21)
        self.assertEqual(r['n'], 13)
        self.assertLess(r['ci_low'], 0)
        self.assertGreater(r['ci_high'], 0)

    def test_paired_against_reference(self):
        a,b = zip(*SPECS['paired']['pairs'].values())
        ref = ttest_rel(b,a)
        r = analyze(SPECS['paired'])
        self.assertEqual(r['n'], 6)
        self.assertAlmostEqual(r['effect'], 4/3)
        self.assertAlmostEqual(r['p'], ref.pvalue)
        self.assertAlmostEqual(r['ci_low'], ref.confidence_interval().low)

    def test_binary_direction(self):
        r = analyze(SPECS['binary'])
        self.assertAlmostEqual(r['effect'], .25)
        self.assertAlmostEqual(r['statistic'], 2*13/(7*18))
        self.assertAlmostEqual(r['p'], .12738612738612737)
        self.assertIsNone(r['ci_low'])

    def test_anova_known(self):
        r = analyze(SPECS['multiple'])
        self.assertAlmostEqual(r['statistic'], 26/3)
        self.assertAlmostEqual(r['effect'], 13/22)

    def test_holm(self):
        for a,b in zip(holm([.04,.005,.03]), [.06,.015,.06]):
            self.assertAlmostEqual(a,b)
        self.assertEqual(holm([.9,.9,1]), [1.,1.,1.])
        self.assertEqual(holm([]), [])

    def test_holm_invalid(self):
        for val in (-.01, 1.01, float('nan')):
            with self.assertRaises(ValueError):
                holm([val])

    def test_invalid_counts(self):
        for obj in (None, [[0,0],[1,2]], [[2,0],[1,0]], [[True,1],[2,1]],
                    [[1,2],[3]], [[1,-1],[2,3]]):
            with self.subTest(obj=obj), self.assertRaises(ValueError):
                counts(obj)

    def test_invalid_design(self):
        for spec in ({'design':'unknown'}, {'design':'independent_means',
                      'reference':[1,1], 'candidate':[2,2]},
                     {'design':'paired_means','pairs':{'P1':[1,2],'P2':[2,3]}}):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                analyze(spec)

    def test_duplicate_pairs(self):
        with TemporaryDirectory() as d:
            path = Path(d)/'x.json'
            path.write_text('{"case":{"design":"paired_means","pairs":{"P1":[1,2],"P1":[2,3]}}}')
            with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
                run(path, d)

    def test_csv_matches_json(self):
        out = ROOT/'outputs'
        ref = json.loads((out/'report.json').read_text())['scenarios']
        with (out/'comparison.csv').open(newline='') as f:
            table = list(csv.DictReader(f))
        self.assertEqual(table, [{k: '' if v is None else str(v) for k,v in r.items()} for r in ref])

    def test_order_invariance(self):
        with TemporaryDirectory() as d:
            out = Path(d)
            path = out/'x.json'
            path.write_text(json.dumps(dict(reversed(list(SPECS.items())))))
            run(path, out)
            for key in ('report.json','comparison.csv','preview.png'):
                self.assertEqual((out/key).read_bytes(), (ROOT/'outputs'/key).read_bytes())
