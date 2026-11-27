"""Validate examples, input contracts and report invariants."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import csv
import math
import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest
import warnings

import numpy as np

from process_sim.model import (BATCHES, SCENARIOS, Scenario, draw_noise,
                               make_report, simulate, summarize, theoretical_spreads)

ROOT = Path(__file__).resolve().parents[1]


class ModelTests(unittest.TestCase):
    def test_shapes(self):
        a, b = draw_noise(batches=3, max_size=5)
        self.assertEqual(a.shape, (3, 1))
        self.assertEqual(b.shape, (3, 5))

    def test_same_seed(self):
        for a, b in zip(draw_noise(), draw_noise()):
            np.testing.assert_array_equal(a, b)

    def test_different_seeds(self):
        self.assertFalse(np.array_equal(draw_noise(1)[0], draw_noise(2)[0]))

    def test_scalar_model_reference(self):
        a = np.array([[1.0], [-1.0]])
        b = np.array([[-1, 0, 0, 2], [1, 0, 0, -2]])
        want = [[99.6, 100.8, 100.8, 103.2], [100.4, 99.2, 99.2, 96.8]]
        np.testing.assert_allclose(simulate(SCENARIOS[0], a, b), want, rtol=0, atol=1e-12)

    def test_paired_prefix(self):
        noise = draw_noise()
        a, b = [simulate(s, *noise) for s in SCENARIOS[:2]]
        np.testing.assert_array_equal(a, b[:, :4])

    def test_shift(self):
        noise = draw_noise()
        a, b = [simulate(SCENARIOS[i], *noise) for i in (0, 3)]
        np.testing.assert_allclose(b - a, 0.8, rtol=0, atol=1e-12)

    def test_constant_and_boundary(self):
        self.assertEqual(summarize(np.full((2, 4), 100.0)), (100.0, 0, 0, 0, 8))
        self.assertEqual(summarize(np.array([[97, 98, 102, 103]]))[3:], (2, 4))

    def test_mean_axis(self):
        values = np.array([[99, 101], [103, 105]])
        self.assertAlmostEqual(summarize(values)[2], 2.0)

    def test_model_predictions(self):
        expected = [(math.sqrt(2.08), 1.0), (math.sqrt(2.08), math.sqrt(0.73)),
                    (1.0, math.sqrt(0.73)), (math.sqrt(2.08), 1.0)]
        for scenario, want in zip(SCENARIOS, expected):
            np.testing.assert_allclose(theoretical_spreads(scenario), want, atol=1e-12, rtol=0)

    def test_normal_tail_and_spread_for_reference_seed(self):
        noise = draw_noise()
        for scenario in SCENARIOS:
            _, sd, avg_sd, out, total = summarize(simulate(scenario, *noise))
            ref_sd, ref_avg = theoretical_spreads(scenario)
            root = math.sqrt(2) * ref_sd
            tail = (math.erfc((2 - scenario.shift) / root)
                    + math.erfc((2 + scenario.shift) / root)) / 2
            self.assertLess(abs(out / total - tail), 0.025)
            self.assertLess(abs(sd - ref_sd), 0.06)
            self.assertLess(abs(avg_sd - ref_avg), 0.06)

    def test_invalid_shape(self):
        for a, b in [(np.zeros(3), np.zeros((3, 4))),
                     (np.zeros((3, 1)), np.zeros((3, 2))),
                     (np.zeros((0, 1)), np.zeros((0, 4)))]:
            with self.subTest(a=a.shape, b=b.shape), self.assertRaises(ValueError):
                simulate(SCENARIOS[0], a, b)

    def test_invalid_model_parameters(self):
        for s in (Scenario('bad', 4, -1), Scenario('bad', 4, 1, shift=math.inf)):
            with self.subTest(s=s), self.assertRaises(ValueError):
                simulate(s, np.zeros((1, 1)), np.zeros((1, 4)))

    def test_invalid_summary(self):
        for x in (np.array([1, 2]), np.zeros((0, 1)), np.array([[math.nan]])):
            with self.subTest(x=x), self.assertRaises(ValueError):
                summarize(x)
        with self.assertRaises(ValueError):
            summarize(np.zeros((2, 1)), tolerance=-1)

    def test_report_counts_and_rates(self):
        lines = make_report().splitlines()
        rows = list(csv.DictReader(lines[1:]))
        self.assertEqual(len(rows), len(SCENARIOS))
        for row, scenario in zip(rows, SCENARIOS):
            out, total = int(row['out']), int(row['total'])
            self.assertEqual(row['scenario'], scenario.name)
            self.assertEqual(total, BATCHES * scenario.size)
            self.assertTrue(0 <= out <= total)
            self.assertEqual(row['out_rate'], f'{out / total:.2%}')

    def test_cli_output(self):
        done = subprocess.run([sys.executable, '-m', 'process_sim', '--seed', '1402'],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual((done.returncode, done.stderr), (0, ''))
        self.assertEqual(done.stdout, (ROOT / 'outputs/report.txt').read_text())

    def test_cli_bad_seed(self):
        done = subprocess.run([sys.executable, '-m', 'process_sim', '--seed', '-1'],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(done.returncode, 2)
        self.assertIn('seed must be a nonnegative integer', done.stderr)
        self.assertEqual(done.stdout, '')


class ExampleTests(unittest.TestCase):
    pass


def make_test(item):
    def test(self):
        path = ROOT / item['file']
        self.assertTrue(path.read_text().isascii())
        output, errors = StringIO(), StringIO()
        caught = None
        with warnings.catch_warnings(), redirect_stdout(output), redirect_stderr(errors):
            warnings.simplefilter('error')
            try:
                runpy.run_path(str(path), run_name='__main__')
            except Exception as exc:
                caught = type(exc).__name__
                self.assertTrue(str(exc).isascii())
        self.assertEqual(caught, item['exception'])
        self.assertEqual(output.getvalue(), item['stdout'])
        self.assertTrue(output.getvalue().isascii())
        self.assertEqual(errors.getvalue(), '')
        if 'correct_stdout' in item:
            self.assertNotEqual(output.getvalue(), item['correct_stdout'])
    return test


catalog = json.loads((ROOT / 'examples/catalog.json').read_text())
for group, items in catalog.items():
    for item in items:
        setattr(ExampleTests, f"test_{group}_{item['id']}", make_test(item))
