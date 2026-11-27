"""Check teaching files and independently verify the bootstrap report."""
from contextlib import redirect_stdout
from io import StringIO
import csv
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from bootstrap_lab.core import resample, percentile, student, load, run

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/readings.csv'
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
    def report(self):
        return json.loads((ROOT/'outputs/report.json').read_text())

    def test_exact_toy_approximation(self):
        values, counts = np.unique(resample([2, 6], 20000), return_counts=True)
        np.testing.assert_array_equal(values, [2, 4, 6])
        np.testing.assert_allclose(counts/20000, [.25, .50, .25], atol=.02)

    def test_resample_axis_shape_and_generator(self):
        x = np.array([2, 8, 15, 40])
        indices = np.random.default_rng(32).integers(4, size=(1300, 4))
        for stat, agg in [('mean', np.mean), ('median', np.median)]:
            np.testing.assert_array_equal(resample(x, 1300, statistic=stat), agg(x[indices], axis=1))

    def test_reject_invalid_vector(self):
        for data in ([2], [[2, 3]], [2, math.inf], list(range(2001))):
            with self.subTest(data_size=len(data)), self.assertRaises(ValueError):
                resample(data)

    def test_reject_invalid_config(self):
        for kwargs in (dict(reps=1), dict(reps=20001), dict(reps=True), dict(seed=-1),
                       dict(seed=2**32), dict(seed=True), dict(statistic='range')):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                resample([2, 3], **kwargs)

    def test_percentile_independent_interpolation(self):
        self.assertEqual(percentile([8, 4, 6, 2], .50), (3.5, 6.5))
        self.assertEqual(percentile(resample([3, 3], 50)), (3., 3.))

    def test_limits(self):
        for function in (percentile, student):
            for level in (0, 1, True, math.nan, 95):
                with self.subTest(level=level), self.assertRaises(ValueError):
                    function([2, 3], level)
            with self.assertRaises(ValueError):
                function([2, math.nan])

    def test_t_independent_manual(self):
        lo, hi = student([2, 4, 6])
        margin = 4.302652729696142*2/math.sqrt(3)
        self.assertAlmostEqual(lo, 4-margin)
        self.assertAlmostEqual(hi, 4+margin)

    def test_csv_validation(self):
        header = 'batch_id,reading_id,score\n'
        valid = 'A,1,1\nA,2,2\nB,3,3\nB,4,4\n'
        with TemporaryDirectory() as d:
            p = Path(d)/'input.csv'
            for bad in ('wrong\n'+valid, header, header+valid+'B,5,5\n',
                        header+valid.replace('B,4', 'B,2'), header+valid.replace('B,4,4', 'B,4,nan'),
                        header+valid.replace('B,4,4', 'B,4'), header+valid.replace('A,1', ',1')):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    p.write_text(bad)
                    load(p)

    def test_reference_intervals(self):
        report = self.report()
        self.assertEqual((report['batches'], report['readings_per_batch'], report['reps']), (8, 5, 10000))
        row, batch, t_row = report['methods']
        self.assertIn('diagnostic only', report['scope'])
        self.assertEqual([m['units'] for m in (row,batch,t_row)], [40,8,8])
        self.assertEqual([m['estimate'] for m in (row,batch,t_row)], [12.25]*3)
        self.assertEqual((batch['lower'], batch['upper']), (10.25, 14.375))
        self.assertLess(row['width'], batch['width'])
        self.assertAlmostEqual(t_row['width'], 5.49125481865)
        for method in report['methods']:
            self.assertAlmostEqual(method['width'], method['upper']-method['lower'])

    def test_csv_matches_json(self):
        with (ROOT/'outputs/interval-comparison.csv').open(newline='') as f:
            for line, row in zip(csv.DictReader(f), self.report()['methods'], strict=True):
                self.assertEqual(line, {k:str(v) for k, v in row.items()})

    def test_reproduce_with_reordered_input(self):
        with TemporaryDirectory() as d:
            p = Path(d)
            header, *rows = DATA.read_text().splitlines()
            (p/'reordered.csv').write_text('\n'.join([header, *reversed(rows)])+'\n')
            run(p/'reordered.csv', p/'out')
            for name in ('report.json', 'interval-comparison.csv', 'preview.png'):
                self.assertEqual((p/'out'/name).read_bytes(), (ROOT/'outputs'/name).read_bytes())

    def test_cluster_index_equivalence(self):
        groups = np.array(list(load(DATA).values()))
        index = np.array([[0, 0, 1, 1, 2, 2, 7, 7], [1, 2, 3, 4, 0, 3, 6, 7]])
        np.testing.assert_allclose(groups[index].mean(axis=(1,2)), groups.mean(axis=1)[index].mean(axis=1))
