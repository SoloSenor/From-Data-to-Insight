import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase

import pandas as pd
from PIL import Image, ImageChops

from eda_audit.core import build, claim_log, paired_summary, parse_data, read_data, summarize

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
RAW = (DATA / 'pellets.csv').read_bytes()
HEADER = RAW.splitlines()[0] + b'\n'


class ContractTests(TestCase):
    def test_identity_labels_and_sort_order(self):
        x = read_data(DATA / 'pellets.csv')
        self.assertEqual(x['batch_id'].tolist(), [f'{n:03d}' for n in range(1, 17)])
        self.assertEqual(str(x['batch_id'].dtype), 'string')
        self.assertEqual(str(x['strength_n'].dtype), 'Float64')
        reversed_raw = HEADER + b'\n'.join(reversed(RAW.splitlines()[1:])) + b'\n'
        pd.testing.assert_frame_equal(parse_data(reversed_raw), x)

    def test_reject_invalid_csv_schema(self):
        cases = [b'', HEADER, RAW.replace(b'strength_n', b'strength_kg'),
                 HEADER + b'001,baseline,day,8,0,extra\n',
                 HEADER + b'001,baseline,day,8\n']
        for raw in cases:
            with self.subTest(raw=raw), self.assertRaisesRegex(ValueError, 'schema'):
                parse_data(raw)

    def test_reject_duplicates_and_bad_ids(self):
        for line in (RAW.splitlines()[1], b'01,current,day,8,300',
                     b'ABC,current,day,8,300'):
            with self.subTest(line=line), self.assertRaisesRegex(ValueError, 'Batch IDs'):
                parse_data(RAW + line + b'\n')

    def test_reject_unknown_categories(self):
        for line in (b'017,future,day,8,300', b'017,current,late,8,300'):
            with self.subTest(line=line), self.assertRaisesRegex(ValueError, 'category'):
                parse_data(RAW + line + b'\n')

    def test_reject_invalid_numeric_tokens(self):
        for line in (b'017,current,day,100.01,300', b'017,current,day,-1,300',
                     b'017,current,day,8,-1', b'017,current,day,8,nan',
                     b'017,current,day,8,inf', b'017,current,day,8,not-a-number'):
            with self.subTest(line=line), self.assertRaisesRegex(ValueError, 'numeric'):
                parse_data(RAW + line + b'\n')

    def test_zero_stays_observed_blank_stays_missing(self):
        x = parse_data(HEADER + b'001,baseline,day,0,0\n002,baseline,day,,\n')
        self.assertEqual(x.at[0, 'strength_n'], 0)
        self.assertTrue(pd.isna(x.at[1, 'strength_n']))
        p = summarize(x, ['period']).iloc[0]
        self.assertEqual((p.rows, p.measured, p.missing, p.coverage, p.mean_n), (2, 1, 1, .5, 0))

    def test_period_means_and_coverages_from_known_sums(self):
        p = summarize(read_data(DATA / 'pellets.csv'), ['period']).set_index('period')
        self.assertEqual(p['rows'].tolist(), [8, 8])
        self.assertEqual(p['measured'].tolist(), [8, 7])
        self.assertEqual(p['coverage'].tolist(), [1, 7/8])
        self.assertAlmostEqual(p.at['baseline', 'mean_n'], 2640/8)
        self.assertAlmostEqual(p.at['current', 'mean_n'], 2185/7)
        self.assertEqual(p['median_n'].tolist(), [335, 305])

    def test_stratified_changes_and_counts(self):
        s = summarize(read_data(DATA / 'pellets.csv'), ['period', 'shift'])
        self.assertEqual(s['rows'].tolist(), [6, 2, 2, 6])
        self.assertEqual(s['measured'].tolist(), [6, 2, 2, 5])
        self.assertEqual(s['mean_n'].tolist(), [345, 285, 355, 295])
        self.assertEqual(s['coverage'].tolist(), [1, 1, 1, 5/6])
        s1 = s.pivot(index='shift', columns='period', values='mean_n')
        self.assertEqual((s1['current'] - s1['baseline']).tolist(), [10, 10])

    def test_empty_cell_and_all_missing_cell_distinguished(self):
        x = parse_data(HEADER + b'001,baseline,day,8,\n')
        s = summarize(x, ['period', 'shift']).set_index(['period', 'shift'])
        a, b = s.loc[('baseline', 'day')], s.loc[('baseline', 'night')]
        self.assertEqual((a.rows, a.measured, a.coverage), (1, 0, 0))
        self.assertEqual((b.rows, b.measured), (0, 0))
        self.assertTrue(pd.isna(b.coverage) and pd.isna(a.mean_n) and pd.isna(b.mean_n))

    def test_pair_counts_and_direction(self):
        p = paired_summary(read_data(DATA / 'pellets.csv')).set_index('shift')
        self.assertEqual(p['complete_pairs'].tolist(), [15, 8, 7])
        self.assertLess(p.loc['all', 'pearson_r'], 0)
        self.assertGreater(p.loc['day', 'pearson_r'], 0)
        self.assertGreater(p.loc['night', 'pearson_r'], 0)

    def test_constant_and_few_pairs_undefined(self):
        x = parse_data(HEADER + b'001,baseline,day,8,100\n002,baseline,day,8,110\n'
                       b'003,baseline,day,8,120\n004,current,night,9,\n')
        p = paired_summary(x).set_index('shift')
        self.assertEqual(p['complete_pairs'].tolist(), [3, 3, 0])
        self.assertTrue(p['pearson_r'].isna().all())

    def test_claim_log_changes_with_data(self):
        x = read_data(DATA / 'pellets.csv')
        def log(frame):
            return [r['status'] for r in claim_log(summarize(frame, ['period']),
                                                   summarize(frame, ['period', 'shift']))]
        self.assertEqual(log(x), ['observed_change', 'not_supported', 'descriptive_only', 'unresolved'])
        absent = x.loc[x['period'].eq('baseline')]
        self.assertEqual(log(absent)[:2], ['not_evaluable', 'not_evaluable'])
        x['strength_n'] = x['strength_n'].where(x['strength_n'].isna(), 100)
        self.assertEqual(log(x)[:2], ['no_observed_change', 'not_evaluable'])
        x.loc[x['period'].eq('current') & x['strength_n'].notna(), 'strength_n'] = 110
        self.assertEqual(log(x)[:2], ['observed_change', 'same_direction'])

    def test_existing_destination_untouched(self):
        with TemporaryDirectory() as d:
            Path(d, 'sentinel').write_text('keep', encoding='ascii')
            with self.assertRaises(FileExistsError):
                build(DATA, d)
            self.assertEqual(sorted(p.name for p in Path(d).iterdir()), ['sentinel'])

    def test_invalid_input_creates_no_destination(self):
        with TemporaryDirectory() as d:
            folder = Path(d)
            (folder / 'pellets.csv').write_bytes(b'bad')
            with self.assertRaises(ValueError):
                build(folder, folder / 'out')
            self.assertFalse((folder / 'out').exists())

    def test_cli_success_and_refusal_to_overwrite(self):
        with TemporaryDirectory() as d:
            out = Path(d) / 'out'
            exe = [sys.executable] + (['-O'] if sys.flags.optimize else [])
            cmd = [*exe, '-m', 'eda_audit', str(DATA), '--out-dir', str(out)]
            ok = subprocess.run(cmd, cwd=ROOT, capture_output=True, check=True)
            self.assertEqual(ok.stderr, b'')
            self.assertEqual(ok.stdout, (out / 'eda-log.json').read_bytes())
            fail = subprocess.run(cmd, cwd=ROOT, capture_output=True)
            self.assertEqual(fail.returncode, 2)
            self.assertIn(b'Input/output error', fail.stderr)
            self.assertEqual(fail.stdout, b'')

    def test_reference_outputs_and_plot_pixels(self):
        with TemporaryDirectory() as d:
            out = Path(d) / 'out'
            result = build(DATA, out)
            self.assertEqual(result['input_sha256'], hashlib.sha256(RAW).hexdigest())
            names = {'eda-log.json', 'period-summary.csv', 'shift-summary.csv',
                     'pairs.csv', 'moisture-strength.png'}
            self.assertEqual({p.name for p in out.iterdir()}, names)
            for n in names - {'moisture-strength.png'}:
                actual = (out / n).read_bytes()
                self.assertEqual(actual, (ROOT / 'outputs' / n).read_bytes())
                self.assertTrue(actual.isascii())
            with Image.open(out / 'moisture-strength.png') as a, Image.open(
                    ROOT / 'outputs/moisture-strength.png') as b:
                self.assertEqual((a.format, a.size), ('PNG', (896, 560)))
                self.assertIsNone(ImageChops.difference(a.convert('RGB'), b.convert('RGB')).getbbox())
            self.assertEqual((DATA / 'pellets.csv').read_bytes(), RAW)
