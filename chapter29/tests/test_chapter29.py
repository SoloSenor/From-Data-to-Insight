"""Check teaching files and independently verify the probability report."""
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
import csv
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from probability_lab.core import bayes, compare, ratio, read_alerts, read_groups

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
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
    def result(self):
        return json.loads((ROOT / 'outputs/report.json').read_text(encoding='ascii'))

    def test_table_and_conditions(self):
        r = read_alerts(DATA / 'alerts.csv')
        self.assertEqual(r, {('present', 'yes'): 18, ('present', 'no'): 2,
                             ('absent', 'yes'): 98, ('absent', 'no'): 882})
        b = self.result()['baseline']
        for key, exact in {'prior': Fraction(1, 50), 'sensitivity': Fraction(9, 10),
                           'false_positive_rate': Fraction(1, 10),
                           'joint_probability': Fraction(9, 500),
                           'alert_probability': Fraction(29, 250),
                           'posterior': Fraction(9, 58)}.items():
            self.assertAlmostEqual(b[key], float(exact))

    def test_bayes_independent_fraction(self):
        for row, prior in zip(self.result()['prior_sensitivity'], map(Fraction, ('0.02', '0.10', '0.30')), strict=True):
            p_alert = prior*Fraction(9, 10) + (1-prior)*Fraction(1, 10)
            self.assertEqual(row['prior'], float(prior))
            self.assertAlmostEqual(row['alert_probability'], float(p_alert))
            self.assertAlmostEqual(row['posterior'], float(prior*Fraction(9, 10)/p_alert))

    def test_bayes_boundaries(self):
        self.assertEqual(bayes(0, 1, 1), 0)
        self.assertEqual(bayes(1, 1, 1), 1)
        with self.assertRaisesRegex(ValueError, 'zero-probability'):
            bayes(1, 0, 1)

    def test_bayes_tiny_nonzero_products(self):
        self.assertEqual(bayes(1e-250, 1e-250, 0), 1)

    def test_invalid_bayes_inputs(self):
        for p in (-1, 1.1, True, '0.2', float('inf'), float('nan')):
            for i in range(3):
                args = [0.2, 0.9, 0.1]
                args[i] = p
                with self.subTest(args=args), self.assertRaises(ValueError):
                    bayes(*args)

    def test_invalid_ratios(self):
        for args in ((-1, 4), (4, 3), (0, 0), (1.0, 2), (1, True)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                ratio(*args)
        self.assertEqual(ratio(0, 1), 0)
        self.assertEqual(ratio(1, 1), 1)

    def test_invalid_alert_files(self):
        good = (DATA/'alerts.csv').read_text().splitlines()
        with TemporaryDirectory() as directory:
            p = Path(directory) / 'alerts.csv'
            for rows in ([], good[:-1], good + good[1:2], good + ['unknown,yes,1'],
                         good + ['present,yes,-1'], ['bad,header,here'] + good[1:]):
                with self.subTest(rows=rows), self.assertRaises(ValueError):
                    p.write_text('\n'.join(rows) + '\n')
                    read_alerts(p)

    def test_invalid_group_files(self):
        good = (DATA/'group-histogram.csv').read_text().splitlines()
        zero = [good[0]] + [f'{k},0' for k in range(11)]
        with TemporaryDirectory() as directory:
            p = Path(directory) / 'group-histogram.csv'
            for rows in (good[:-1], good + good[1:2], good + ['11,0'], good + ['a,1'], zero):
                with self.subTest(rows=rows), self.assertRaises(ValueError):
                    p.write_text('\n'.join(rows) + '\n')
                    read_groups(p)

    def test_model_against_exact_binomial_formula(self):
        report = self.result()
        self.assertEqual((report['groups'], report['trials_per_group'], report['model_p']), (40, 10, 0.116))
        p = Fraction(29, 250)
        rows = report['histogram']
        self.assertEqual([row['alerts'] for row in rows], list(range(11)))
        for k, row in enumerate(rows):
            exact = math.comb(10, k)*p**k*(1-p)**(10-k)
            self.assertTrue(math.isclose(row['model_mass'], float(exact), rel_tol=1e-12))
            self.assertEqual(row['observed_share'], row['groups']/40)
        self.assertAlmostEqual(math.fsum(row['model_mass'] for row in rows), 1)
        self.assertAlmostEqual(math.fsum(row['observed_share'] for row in rows), 1)
        self.assertEqual(rows[1]['groups'], 26)
        self.assertEqual(rows[10]['observed_share'], 0)
        self.assertGreater(rows[10]['model_mass'], 0)

    def test_csv_matches_json(self):
        with (ROOT/'outputs/group-comparison.csv').open(encoding='ascii', newline='') as f:
            rows = list(csv.DictReader(f))
        for c, j in zip(rows, self.result()['histogram'], strict=True):
            self.assertEqual(c, {k: str(v) for k, v in j.items()})

    def test_outputs_reproducible_after_reordering(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)
            for name in ('alerts.csv', 'group-histogram.csv'):
                header, *rows = (DATA/name).read_text().splitlines()
                (path/name).write_text('\n'.join([header, *reversed(rows)]) + '\n')
            out = path/'out'
            compare(path, out)
            for name in ('report.json', 'group-comparison.csv', 'preview.png'):
                self.assertEqual((out/name).read_bytes(), (ROOT/'outputs'/name).read_bytes())

    def test_empty_comparison_fails_before_outputs(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)
            (path/'alerts.csv').write_text('status,alert,count\npresent,yes,0\npresent,no,0\nabsent,yes,0\nabsent,no,0\n')
            with self.assertRaises(ValueError):
                compare(path, path/'out')
            self.assertFalse((path/'out').exists())


