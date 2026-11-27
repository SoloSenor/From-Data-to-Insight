"""Verify the chapter and its executable artifacts with unittest."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np
import pandas as pd
from PIL import Image

from sales_rel.charts import distribution_chart, facet_chart, scatter_chart
from sales_rel.metrics import complete_pairs, describe_pairs, make_report, render_report
from sales_rel.source import HEADER, read_orders

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/orders.csv'
CATALOG = json.loads((ROOT / 'examples/catalog.json').read_text())


def run_case(item):
    def test(self):
        path = ROOT / item['file']
        source = path.read_text(encoding='ascii')
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            if item['exception']:
                with self.assertRaises(Exception) as ctx:
                    exec(compile(source, str(path), 'exec'), {'__name__': '__main__'})
                self.assertEqual(type(ctx.exception).__name__, item['exception'])
                self.assertTrue(str(ctx.exception).isascii())
            else:
                exec(compile(source, str(path), 'exec'), {'__name__': '__main__'})
        self.assertEqual(out.getvalue(), item['stdout'])
        self.assertTrue(out.getvalue().isascii())
        self.assertEqual(err.getvalue(), '')
    return test


class CatalogTest(unittest.TestCase):
    def test_catalog_counts(self):
        self.assertEqual([len(CATALOG[c]) for c in ('examples', 'solutions', 'intentional')], [30, 12, 8])
        paths = [v['file'] for records in CATALOG.values() for v in records]
        self.assertEqual(len(set(paths)), 50)
        self.assertEqual(len(list((ROOT / 'examples').glob('*/*.py'))), 50)

    def test_analytical_errors_distinguish_wrong_from_correct(self):
        for row in CATALOG['intentional']:
            if not row['exception']:
                self.assertNotEqual(row['stdout'], row['correct_stdout'])


for category, records in CATALOG.items():
    for item in records:
        setattr(CatalogTest, f'test_{category}_{item["id"]}', run_case(item))


class ProjectTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame = read_orders(DATA)
        cls.report = make_report(cls.frame)

    def from_csv(self, rows, header=','.join(HEADER)):
        with TemporaryDirectory() as tmp:
            file = Path(tmp) / 'orders.csv'
            file.write_text(header + '\n' + rows, encoding='utf-8')
            return read_orders(file)

    def test_input_types_ids_and_missing_values(self):
        f = self.frame
        self.assertEqual(f.columns.tolist(), HEADER)
        self.assertEqual(f.dtypes.astype(str).tolist(), ['string', 'string', 'float64', 'float64', 'int64'])
        self.assertEqual(len(f), 12)
        self.assertTrue(f['order_id'].is_unique)
        self.assertEqual(f.loc[f['discount_pct'].isna(), 'order_id'].tolist(), ['S06'])
        self.assertEqual(f.loc[f['net_total'].isna(), 'order_id'].tolist(), ['W06'])

    def test_reject_bad_header_and_field_count(self):
        with self.assertRaisesRegex(ValueError, 'header'):
            self.from_csv('S01,Store,0,1,1\n', 'order_id,amount')
        with self.assertRaisesRegex(ValueError, 'column count'):
            self.from_csv('S01,Store,0,1\n')

    def test_reject_duplicate_order_id(self):
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            self.from_csv('S01,Store,0,1,1\nS01,Web,2,3,1\n')

    def test_reject_unknown_group_and_invalid_id(self):
        with self.assertRaisesRegex(ValueError, 'channel'):
            self.from_csv('S01,Other,0,1,1\n')
        with self.assertRaisesRegex(ValueError, 'order ID'):
            self.from_csv('S,Web,0,1,1\n')

    def test_reject_bad_numeric_values(self):
        for field in ('nan', 'inf', '-1', '101', 'not-a-number'):
            with self.subTest(value=field), self.assertRaises(ValueError):
                self.from_csv(f'S01,Store,{field},1,1\n')
        with self.assertRaises(ValueError):
            self.from_csv('S01,Store,0,-1,1\n')

    def test_reject_invalid_units(self):
        for units in ('', '-1', '0', '1.5', '101'):
            with self.subTest(units=units), self.assertRaisesRegex(ValueError, 'unit count'):
                self.from_csv(f'S01,Store,2,3,{units}\n')

    def test_reject_malformed_csv(self):
        with self.assertRaisesRegex(ValueError, 'Malformed'):
            self.from_csv('S01,Store,"0,1,1\n')

    def test_zero_is_an_observation(self):
        f = self.from_csv('S01,Store,0,0,1\n')
        r = make_report(f).loc['ALL']
        self.assertEqual((r.recorded, r.pairs, r.net_sum, r.net_median), (1, 1, 0, 0))

    def test_empty_input_gives_no_observations(self):
        r = make_report(self.from_csv(''))
        self.assertEqual(r['orders'].tolist(), [0, 0, 0])
        self.assertTrue(r[['net_sum', 'net_median', 'pearson', 'spearman']].isna().all().all())
        self.assertIn('NA', render_report(r))

    def test_pairs_keep_rows_aligned(self):
        x = complete_pairs(self.frame)
        self.assertEqual(len(x), 10)
        self.assertEqual(set(self.frame['order_id']) - set(x['order_id']), {'S06', 'W06'})

    def test_report_has_correct_denominators(self):
        r = self.report
        self.assertEqual(r.index.tolist(), ['ALL', 'Store', 'Web'])
        self.assertEqual(r[['orders', 'recorded', 'pairs']].values.tolist(), [[12, 11, 10], [6, 6, 5], [6, 5, 5]])

    def test_amount_sums_and_medians(self):
        r = self.report
        self.assertEqual(r['net_sum'].tolist(), [863, 286, 577])
        self.assertEqual(r['net_median'].tolist(), [54, 49, 115])
        self.assertEqual(r.loc['ALL', 'net_sum'], r.loc[['Store', 'Web'], 'net_sum'].sum())

    def test_correlations_match_independent_pearson(self):
        for name in self.report.index:
            f = self.frame if name == 'ALL' else self.frame[self.frame['channel'] == name]
            pairs = f[['discount_pct', 'net_total']].to_numpy()
            pairs = pairs[np.isfinite(pairs).all(axis=1)]
            centered = pairs - pairs.mean(axis=0)
            a, b = centered.T
            r = math.fsum(a * b) / math.sqrt(math.fsum(a * a) * math.fsum(b * b))
            self.assertAlmostEqual(self.report.loc[name, 'pearson'], r, places=12)

    def test_simpson_signs_and_ranges(self):
        r = self.report[['pearson', 'spearman']]
        self.assertTrue((r.loc['ALL'] > 0).all())
        self.assertTrue((r.loc[['Store', 'Web']] < 0).all().all())
        f = complete_pairs(self.frame)
        span = f.groupby('channel')['discount_pct'].agg(['min', 'max'])
        self.assertLess(span.loc['Store', 'max'], span.loc['Web', 'min'])

    def test_constant_and_small_samples_are_undefined(self):
        for x, y in [([1, 1, 1], [1, 3, 2]), ([1, 2], [2, 3])]:
            p = describe_pairs(pd.DataFrame({'discount_pct': x, 'net_total': y}))
            self.assertEqual(p['pairs'], len(x))
            self.assertTrue(math.isnan(p['pearson']) and math.isnan(p['spearman']))

    def test_rank_ties_average_before_correlation(self):
        p = describe_pairs(pd.DataFrame({'discount_pct': [1, 1, 2, 3], 'net_total': [1, 2, 3, 4]}))
        self.assertAlmostEqual(p['spearman'], math.sqrt(.9), places=12)

    def test_scatter_coordinates_sizes_and_legends(self):
        ax = scatter_chart(self.frame).axes[0]
        for channel, series in zip(('Store', 'Web'), ax.collections):
            f = complete_pairs(self.frame[self.frame['channel'] == channel])
            np.testing.assert_allclose(series.get_offsets(), f[['discount_pct', 'net_total']].to_numpy())
            np.testing.assert_array_equal(series.get_sizes(), 12 * f['units'])
        self.assertEqual([p.get_text() for p in ax.get_legend().get_texts()], ['Store (n=5)', 'Web (n=5)'])
        self.assertEqual(len(ax.artists), 1)

    def test_facet_has_common_axes_and_five_points_each(self):
        a, b = facet_chart(self.frame).axes
        self.assertTrue(a.get_shared_x_axes().joined(a, b))
        self.assertTrue(a.get_shared_y_axes().joined(a, b))
        self.assertEqual(a.get_xlim(), b.get_xlim())
        self.assertEqual(a.get_ylim(), b.get_ylim())
        self.assertEqual([len(x.collections[0].get_offsets()) for x in (a, b)], [5, 5])

    def test_boxplot_uses_all_net_values(self):
        ax = distribution_chart(self.frame).axes[0]
        self.assertEqual([len(s.get_offsets()) for s in ax.collections], [6, 5])
        self.assertIn(51, ax.collections[0].get_offsets()[:, 1])
        self.assertTrue(all(t.get_text().isascii() for t in ax.get_xticklabels()))

    def test_cli_round_trip_with_real_png_files(self):
        with TemporaryDirectory() as tmp:
            run = subprocess.run([sys.executable, '-m', 'sales_rel', str(DATA), '--out-dir', tmp],
                                 cwd=ROOT, capture_output=True, text=True, check=True)
            self.assertEqual(run.stderr, '')
            self.assertEqual(run.stdout, render_report(self.report) + '\n')
            self.assertEqual((Path(tmp) / 'report.txt').read_text(), run.stdout)
            for name in ('sales-scatter.png', 'sales-facets.png', 'sales-distributions.png'):
                with Image.open(Path(tmp) / name) as img:
                    self.assertEqual(img.format, 'PNG')
                    self.assertGreater(img.width, 900)
                    img.verify()

    def test_cli_fails_cleanly_on_invalid_data(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bad.csv'
            path.write_text('bad\n', encoding='ascii')
            out = Path(tmp) / 'out'
            run = subprocess.run([sys.executable, '-m', 'sales_rel', str(path), '--out-dir', str(out)],
                                 cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(run.returncode, 2)
            self.assertTrue(run.stderr.startswith('Error:'))
            self.assertFalse(out.exists())


if __name__ == '__main__':
    unittest.main()
