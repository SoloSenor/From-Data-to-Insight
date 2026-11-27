from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import pandas as pd

from time_audit.core import SCENARIOS, build, compare, findings, read_monthly, rolling_view

DATA = Path(__file__).resolve().parents[1] / 'data'


class Chapter26Tests(TestCase):
    def setUp(self):
        self.x = read_monthly(DATA / 'monthly.csv')

    def test_calendar_and_counts(self):
        self.assertEqual(len(self.x), 24)
        self.assertEqual(int(self.x['recorded'].sum()), 23)
        self.assertEqual(int(self.x['strength_n'].count()), 22)

    def test_missing_provenance(self):
        for month, recorded in [('2024-02', False), ('2024-04', True)]:
            self.assertEqual(bool(self.x.loc[month, 'recorded']), recorded)
            self.assertTrue(pd.isna(self.x.loc[month, 'strength_n']))

    def test_strict_rolling_restarts(self):
        r = rolling_view(self.x)
        self.assertTrue(pd.isna(r.loc['2024-07', 'strict_same_method_mean_3m']))
        self.assertEqual(r.loc['2024-09', 'strict_same_method_mean_3m'], 333)

    def test_loose_rolling_reports_different_denominator(self):
        r = rolling_view(self.x)
        self.assertEqual(r.loc['2024-03', 'observed_count_3m'], 2)
        self.assertEqual(r.loc['2024-03', 'observed_mean_3m'], 298)

    def test_reference_sensitivities(self):
        expected = {'h1_mean': 27.5, 'h1_median': -3, 'h1_exclude_flag': -5,
                    'h1_paired_mean': 27, 'h1_paired_exclude_flag': -4,
                    'q1_mean': -4, 'q2_mean': 59, 'q2_median': 59}
        for k, delta in expected.items():
            with self.subTest(k=k):
                self.assertAlmostEqual(compare(self.x, k)['delta_n'], delta)

    def test_full_year_incompatible_methods(self):
        r = compare(self.x, 'full_mean')
        self.assertEqual(r['methods_2024'], 'A,B')
        self.assertFalse(r['same_single_method'])

    def test_empty_window_is_not_zero_or_flat(self):
        x = self.x.copy()
        x.loc['2024-01':'2024-06', 'strength_n'] = float('nan')
        r = compare(x, 'h1_mean')
        self.assertIsNone(r['delta_n'])
        self.assertEqual(r['direction'], 'unavailable')
        self.assertEqual(findings([compare(x, k) for k in SCENARIOS])[
            'h1_direction_status'], 'insufficient_data')

    def test_flagged_value_is_preserved(self):
        self.assertEqual(self.x.loc['2024-06', 'strength_n'], 430)
        self.assertEqual(int(self.x['flagged'].sum()), 1)
        self.assertEqual(compare(self.x, 'h1_mean')['used_2024'], 4)
        self.assertEqual(compare(self.x, 'h1_exclude_flag')['used_2024'], 3)

    def test_pairing_after_exclusion(self):
        r = compare(self.x, 'h1_paired_exclude_flag')
        self.assertEqual((r['used_2023'], r['used_2024']), (3, 3))
        self.assertEqual(r['value_2023'], 304)

    def test_unknown_scenario(self):
        with self.assertRaises(ValueError):
            compare(self.x, 'invalid')

    def test_reject_invalid_inputs(self):
        prefix = 'month,method,strength_n\n'
        cases = ['2024-13,A,300\n', '2024-09,A,300\n', '2023-01,A,nan\n',
                 '2023-01,A,inf\n', '2023-01,A,-1\n', '2023-01,A\n',
                 '2023-01,A,4\n2023-01,A,5\n', '']
        with TemporaryDirectory() as work:
            path = Path(work) / 'data.csv'
            for body in cases:
                with self.subTest(body=body):
                    path.write_text(prefix + body, encoding='ascii')
                    with self.assertRaises(ValueError):
                        read_monthly(path)

    def test_zero_and_input_order(self):
        with TemporaryDirectory() as work:
            path = Path(work) / 'data.csv'
            path.write_text('month,method,strength_n\n2023-02,A,1\n2023-01,A,0\n',
                            encoding='ascii')
            x = read_monthly(path)
            self.assertEqual(x.loc['2023-01', 'strength_n'], 0)
            self.assertEqual(int(x['strength_n'].count()), 2)

    def test_build_matches_reference(self):
        with TemporaryDirectory() as work:
            self.assertEqual(build(DATA, work)['h1_direction_status'], 'sensitive')
            ref = DATA.parent / 'outputs'
            paths = list(Path(work).iterdir())
            self.assertEqual(len(paths), 4)
            for p in paths:
                self.assertEqual(p.read_bytes(), (ref / p.name).read_bytes())
