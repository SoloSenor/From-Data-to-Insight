"""Check teaching files and independently verify the paired-effect report."""
from contextlib import redirect_stdout
from io import StringIO
import csv
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from effect_lab.core import paired_summary, load_pairs, run
from scipy.stats import ttest_1samp

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/paired-scenarios.csv'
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
    def test_fixture_sizes(self):
        self.assertEqual({k: len(v) for k,v in load_pairs(DATA).items()},
                         dict(clear_harm=24, small_precise=100,
                              useful_gain=24, wide_uncertain=6))

    def test_t_and_ci_against_scipy(self):
        for d in load_pairs(DATA).values():
            result = paired_summary(d)
            control = ttest_1samp(d, 0)
            ci = control.confidence_interval()
            for key, val in dict(t=control.statistic, p=control.pvalue,
                                 ci_low=ci.low, ci_high=ci.high).items():
                self.assertTrue(math.isclose(result[key], val, rel_tol=1e-12))

    def test_small_but_significant(self):
        r = paired_summary(load_pairs(DATA)['small_precise'])
        self.assertEqual(r['effect'], .25)
        self.assertTrue(r['reject_zero'])
        self.assertEqual(r['practical_status'], 'within_practical_band')

    def test_wide_is_not_equivalence(self):
        r = paired_summary(load_pairs(DATA)['wide_uncertain'])
        self.assertGreater(r['effect'], 1)
        self.assertFalse(r['reject_zero'])
        self.assertLess(r['ci_low'], 0)
        self.assertGreater(r['ci_high'], 1)
        self.assertEqual(r['practical_status'], 'practical_conclusion_uncertain')

    def test_mirror(self):
        d = load_pairs(DATA)['useful_gain']
        gain, harm = paired_summary(d), paired_summary(-v for v in d)
        self.assertEqual(gain['p'], harm['p'])
        self.assertEqual(gain['ci_low'], -harm['ci_high'])
        self.assertEqual(gain['practical_status'], 'above_benefit_margin')
        self.assertEqual(harm['practical_status'], 'below_harm_margin')

    def test_margin_contact_is_uncertain(self):
        d = load_pairs(DATA)['useful_gain']
        r = paired_summary(d, margin=paired_summary(d)['ci_low'])
        self.assertEqual(r['practical_status'], 'practical_conclusion_uncertain')

    def test_margin_does_not_change_p(self):
        d = [1, 2, 3, 4, 5]
        self.assertEqual(paired_summary(d, margin=1)['p'], paired_summary(d, margin=5)['p'])

    def test_reject_bad_numeric_input(self):
        for data in ([], [2], [2,2], [0, float('nan')], [0, float('inf')]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                paired_summary(data)
        for kwargs in (dict(alpha=1), dict(alpha=0), dict(alpha=float('nan')),
                       dict(margin=0), dict(margin=float('inf'))):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                paired_summary([1,2], **kwargs)

    def test_reject_bad_csv(self):
        header = 'scenario,pair,reference,candidate\n'
        with TemporaryDirectory() as d:
            p = Path(d)/'bad.csv'
            for text in ('a,b\n', header, header+'S,1,2,inf\n', header+'S,1,2,3,4\n',
                         header+'S,1,2\n', header+'S,1,2,3\n'*2, header+'S,,2,3\n',
                         header+'S,1,2,invalid\n', header+'=A,1,2,3\n'):
                p.write_text(text)
                with self.subTest(text=text), self.assertRaises(ValueError):
                    load_pairs(p)

    def test_csv_json_agreement(self):
        out = ROOT/'outputs'
        r = json.loads((out/'report.json').read_text())
        with (out/'comparison.csv').open(newline='') as f:
            csv_rows = list(csv.DictReader(f))
        self.assertEqual(csv_rows, [{k:str(v) for k,v in row.items()} for row in r['scenarios']])

    def test_order_invariance(self):
        with TemporaryDirectory() as d:
            out = Path(d)
            head,*rows = DATA.read_bytes().splitlines()
            swapped = out/'reverse.csv'
            swapped.write_bytes(b'\n'.join([head,*rows[::-1]])+b'\n')
            run(swapped, out)
            for file in ('report.json','comparison.csv','preview.png'):
                self.assertEqual((out/file).read_bytes(), (ROOT/'outputs'/file).read_bytes())

    def test_alpha_changes_ci_not_p(self):
        d = [0,1,2,3,4]
        a,b = (paired_summary(d, alpha=v) for v in (.10,.05))
        self.assertEqual(a['p'], b['p'])
        self.assertGreater(a['ci_low'], b['ci_low'])
