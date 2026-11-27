"""Check teaching files and independently verify the simulation report."""
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import product
import csv
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from simulation_lab.core import compare, exact, read_scenarios, simulate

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
    def test_exact_enumeration(self):
        outcomes = list(product(range(1, 7), repeat=4))
        count = sum(6 in row for row in outcomes)
        self.assertEqual(count, 671)
        self.assertAlmostEqual(exact(1/6, 4), count / len(outcomes))

    def test_weighted_model_independent_reference(self):
        p = Fraction(1, 4)
        weights = [math.prod(p if x else 1-p for x in row)
                   for row in product([0, 1], repeat=4) if any(row)]
        self.assertAlmostEqual(exact(float(p), 4), float(sum(weights)))

    def test_exact_rare(self):
        self.assertTrue(math.isclose(exact(1e-20, 4), 4e-20, rel_tol=1e-13))

    def test_boundaries(self):
        rng = np.random.default_rng(4)
        for p in (0, 1):
            self.assertEqual(exact(p, 4), p)
            flags = simulate(rng, p, 4, 6)
            self.assertEqual(flags.shape, (6,))
            self.assertEqual(flags.dtype, np.dtype(bool))
            self.assertEqual(flags.tolist(), [bool(p)] * 6)

    def test_uses_row_axis(self):
        class Stub:
            def random(self, shape):
                if shape != (2, 3):
                    raise ValueError('Unexpected shape')
                return np.array([[0.1, 0.8, 0.2], [0.5, 0.4, 0.6]])
        self.assertEqual(simulate(Stub(), 0.4, 3, 2).tolist(), [True, False])

    def test_reject_invalid_probabilities(self):
        for p in (True, -0.1, 1.1, '0.5', float('nan'), float('inf')):
            with self.subTest(p=p), self.assertRaises(ValueError):
                exact(p, 4)

    def test_reject_invalid_counts(self):
        for n in (True, 0, -1, 1.2):
            with self.subTest(n=n), self.assertRaises(ValueError):
                simulate(np.random.default_rng(4), 0.2, 4, n)

    def test_reject_excessive_size(self):
        with self.assertRaisesRegex(ValueError, 'exceeds'):
            simulate(np.random.default_rng(4), 0.2, 2, 1_000_001)

    def test_same_stream_recipe(self):
        def run():
            rng = np.random.Generator(np.random.PCG64(16))
            return simulate(rng, 0.22, 3, 512)
        np.testing.assert_array_equal(run(), run())

    def test_bad_csv(self):
        header, row, _ = DATA.read_text().splitlines()
        with TemporaryDirectory() as d:
            p = Path(d) / 'input.csv'
            for data in ('bad\n', header+'\n', f'{header}\n{row}\n{row}\n',
                         f'{header}\n{row},extra\n', f'{header}\nonlyone\n',
                         f'{header}\nmodel,nan,20000,snapshot\n'):
                with self.subTest(data=data), self.assertRaises(ValueError):
                    p.write_text(data)
                    read_scenarios(p)

    def test_report_reproduced_after_row_reordering(self):
        with TemporaryDirectory() as d:
            d = Path(d)
            header, a, b = DATA.read_text().splitlines()
            source = d / 'reordered.csv'
            source.write_text(f'{header}\n{b}\n{a}\n')
            out = d / 'out'
            result = compare(source, out)
            for name in ('report.json', 'report.csv', 'preview.png'):
                self.assertEqual((out/name).read_bytes(), (ROOT/'outputs'/name).read_bytes())
            self.assertEqual([r['hits'] for r in result['rows']], [13624, 10391])

    def test_report_math_and_formats(self):
        result = json.loads((ROOT/'outputs/report.json').read_text(encoding='ascii'))
        self.assertEqual((result['seed'], result['throws'], result['bit_generator']), (2024, 4, 'PCG64'))
        with (ROOT/'outputs/report.csv').open(encoding='ascii', newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 2)
        for r, j in zip(rows, result['rows']):
            self.assertEqual(r['model'], j['model'])
            for key in ('trials', 'hits', 'estimate', 'exact', 'delta', 'mc_se'):
                self.assertEqual(float(r[key]), j[key])
            self.assertEqual(j['estimate'], j['hits']/j['trials'])
            self.assertEqual(j['delta'], j['estimate']-j['exact'])
            self.assertAlmostEqual(j['mc_se'], math.sqrt(j['exact']*(1-j['exact'])/j['trials']))
