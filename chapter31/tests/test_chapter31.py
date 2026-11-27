"""Check teaching files and independently verify the estimation report."""
from contextlib import redirect_stdout
from io import StringIO
import csv
import json
import math
from collections import Counter
from statistics import pstdev
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from estimation_lab.core import Scenario, exact_toy, inspect, load, run, t_interval

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/scenarios.csv'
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
        self.assertTrue(code.isascii())
        self.assertTrue(row['stdout'].isascii())
        self.assertEqual(execute(code), (row['stdout'], row['exception']))
        if 'corrected_source' in row:
            self.assertTrue(row['corrected_source'].isascii())
            self.assertEqual(execute(row['corrected_source']), (row['correct_stdout'], None))
    return check


class Teaching(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old_cwd = Path.cwd()
        os.chdir(ROOT)
        cls.addClassCleanup(os.chdir, cls.old_cwd)


for group, rows in CATALOG.items():
    for row in rows:
        setattr(Teaching, f"test_{group}_{row['id']}", teaching_case(row))


class Project(unittest.TestCase):
    def report(self):
        return json.loads((ROOT/'outputs/report.json').read_text())

    def test_exact_toy_mass(self):
        self.assertEqual(Counter(exact_toy()), {2:1, 3:2, 4:3, 5:2, 6:1})

    def test_exact_toy_se(self):
        self.assertAlmostEqual(pstdev(exact_toy()), math.sqrt(4/3))

    def test_t_interval_manual(self):
        lo, hi = t_interval([2, 4, 6])
        margin = 4.302652729696142*2/math.sqrt(3)
        self.assertAlmostEqual(lo, 4-margin)
        self.assertAlmostEqual(hi, 4+margin)

    def test_t_interval_bad_data_and_levels(self):
        for data, level in (([], .95), ([[1,2]], .95), ([2, math.nan], .95),
                            ([2, 3], 0), ([2, 3], 1), ([2, 3], math.nan), ([2, 3], True)):
            with self.subTest(data=data, level=level), self.assertRaises(ValueError):
                t_interval(data, level)

    def test_scenario_sizes(self):
        for n, reps in ((1, 100), (257, 100), (5, 1), (5, 20001), (5.0, 100), (5, True)):
            with self.subTest(n=n, reps=reps), self.assertRaises(ValueError):
                Scenario('normal', n, reps, .95)
        self.assertEqual(len(load(DATA)), 6)

    def test_csv_rejects_bad_input(self):
        header, row, *_ = DATA.read_text().splitlines()
        with TemporaryDirectory() as d:
            p = Path(d)/'bad.csv'
            for bad in ('bad\n'+row, header, f'{header}\n{row}\n{row}',
                        f'{header}\n{row},extra', f'{header}\nnormal,x,100,0.95'):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    p.write_text(bad+'\n')
                    load(p)

    def test_simulation_shape_and_se(self):
        row, means = inspect(Scenario('normal', 25, 5000, .95), 101)
        self.assertEqual(means.shape, (5000,))
        self.assertAlmostEqual(row['theoretical_se'], .8)
        self.assertLess(abs(row['empirical_se']-.8), .04)
        self.assertLess(abs(row['mean_of_means']-10), .05)

    def test_counts_and_mc_error(self):
        for row in self.report()['scenarios']:
            p = row['covered']/row['reps']
            self.assertEqual(row['coverage'], p)
            self.assertAlmostEqual(row['coverage_mc_se'], math.sqrt(p*(1-p)/row['reps']))
            self.assertGreater(row['mean_interval_width'], 0)

    def test_reference_coverage(self):
        rows = {(r['model'], r['n']): r for r in self.report()['scenarios']}
        self.assertEqual(rows['normal', 5]['covered'], 9506)
        self.assertEqual(rows['shifted_exponential', 5]['covered'], 8795)
        self.assertGreater(rows['shifted_exponential', 80]['coverage'], rows['shifted_exponential', 5]['coverage'])
        self.assertEqual(rows['normal', 5]['theoretical_se'], rows['shifted_exponential', 5]['theoretical_se'])

    def test_csv_matches_json(self):
        with (ROOT/'outputs/scenario-comparison.csv').open(newline='') as f:
            for csv_row, row in zip(csv.DictReader(f), self.report()['scenarios'], strict=True):
                self.assertEqual(csv_row, {k:str(v) for k, v in row.items()})

    def test_reproduce_with_reordered_input(self):
        with TemporaryDirectory() as d:
            p = Path(d)
            header, *rows = DATA.read_text().splitlines()
            (p/'reordered.csv').write_text('\n'.join([header, *reversed(rows)])+'\n')
            run(p/'reordered.csv', p/'out')
            for name in ('report.json', 'scenario-comparison.csv', 'preview.png'):
                self.assertEqual((p/'out'/name).read_bytes(), (ROOT/'outputs'/name).read_bytes())

    def test_seed_validation(self):
        with TemporaryDirectory() as d:
            for seed in (True, -1, 2**32):
                with self.subTest(seed=seed), self.assertRaises(ValueError):
                    run(DATA, Path(d), seed)


