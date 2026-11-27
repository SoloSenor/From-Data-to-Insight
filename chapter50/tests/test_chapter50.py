import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from defense_lab.core import analyze, pilot_gate, read_plan
from release_lab.core import ARTIFACTS, freeze, verify, verify_outputs
from report_lab.core import load

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/inspection.csv'
PLAN = ROOT / 'data/plan.json'


class Capstone(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = analyze(DATA, PLAN)

    def test_reference_rates(self):
        p = self.r['primary']
        self.assertEqual(p['crude_rates'], [624 / 3000, 315 / 3000])
        self.assertEqual(p['baseline_weights'], [.2, .8])
        self.assertAlmostEqual(p['fixed_mix_rates'][1], .2 * (180/2400) + .8 * (135/600))
        self.assertAlmostEqual(p['fixed_mix_change_pp'], -1.3)
        self.assertAlmostEqual(p['composition_pp'], -9)

    def test_group_and_equal_mix(self):
        self.assertAlmostEqual(self.r['group_changes_pp']['A'], -.5)
        self.assertAlmostEqual(self.r['group_changes_pp']['B'], -1.5)
        self.assertAlmostEqual(self.r['sensitivity']['equal_mix_change_pp'], -1)

    def test_stress_formula(self):
        s = self.r['sensitivity']['stress_change_pp']
        self.assertAlmostEqual(s, -1.3 + 100 * .8 * (16/600))
        self.assertEqual(load(DATA)['after', 'B'], (600, 135))

    def test_interval_reference(self):
        p = self.r['primary']['fixed_change_interval_pp']
        s = self.r['sensitivity']['stress_interval_pp']
        for actual, expected in zip(p + s, [-4.275, 1.8083333333333347, -2.275, 4.008333333333333]):
            self.assertAlmostEqual(actual, expected, places=8)

    def test_no_authorization(self):
        d = self.r['decision']
        self.assertFalse(d['primary_upper_passes'])
        self.assertFalse(d['stress_upper_passes'])
        self.assertFalse(d['pilot_authorized'])
        self.assertFalse(d['release_authorized'])
        self.assertEqual(d['recommendation'], 'retain_current_control')

    def test_gate_both_must_pass(self):
        self.assertEqual(pilot_gate(-2, -2.5, 2), 'review_pilot_design')
        self.assertEqual(pilot_gate(-2.5, -2, 2), 'review_pilot_design')
        self.assertEqual(pilot_gate(-2, -1.99, 2), 'retain_current_control')
        self.assertEqual(pilot_gate(-1.99, -2, 2), 'retain_current_control')

    def test_gate_invalid(self):
        for x in (float('nan'), float('inf'), -float('inf')):
            with self.assertRaises(ValueError):
                pilot_gate(-3, x, 2)
        with self.assertRaises(ValueError):
            pilot_gate(-3, -3, 0)

    def test_invalid_plan(self):
        cases = [{'repeats': 0}, {'repeats': 200001}, {'seed': True}, {'seed': -1},
                 {'pilot_margin_pp': float('nan')}, {'extra_after_b_rechecks': -1},
                 {'pilot_margin_pp': 0}, {'unexpected': 1}, {'design': 'observed'}]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'plan.json'
            for change in cases:
                with self.subTest(change=change):
                    path.write_text(json.dumps({**read_plan(PLAN), **change}), encoding='ascii')
                    with self.assertRaises(ValueError):
                        read_plan(path)

    def test_duplicate_plan_key(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'plan.json'
            path.write_text(json.dumps(read_plan(PLAN))[:-1] + ', "seed": 50}', encoding='ascii')
            with self.assertRaisesRegex(ValueError, 'Duplicate'):
                read_plan(path)

    def test_stress_count_overflow(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'plan.json'
            path.write_text(json.dumps({**read_plan(PLAN), 'extra_after_b_rechecks': 466}), encoding='ascii')
            with self.assertRaisesRegex(ValueError, 'exceeds denominator'):
                analyze(DATA, path)

    def test_invalid_data(self):
        good = DATA.read_text(encoding='ascii')
        cases = [good.replace('checks,rechecks', 'n,x'), good + 'before,A,600,48\n',
                 good.replace('A,600,48', 'C,600,48'), good.replace('A,600,48', 'A,0,0'),
                 good.replace('A,600,48', 'A,600,601'), good.replace('after,B,600,135\n', '')]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'inspection.csv'
            for text in cases:
                path.write_text(text, encoding='ascii')
                with self.assertRaises(ValueError):
                    load(path)

    def test_frozen_inventory(self):
        self.assertEqual(verify(ROOT), [])
        self.assertEqual(verify_outputs(ROOT, ROOT / 'outputs'), [])

    def test_manifest_tamper_and_missing(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp)
            for item in ARTIFACTS:
                (dest / item).parent.mkdir(parents=True, exist_ok=True)
                (dest / item).write_bytes((ROOT / item).read_bytes())
            freeze(dest)
            with self.assertRaises(FileExistsError):
                freeze(dest)
            (dest / 'data/plan.json').write_text('{}', encoding='ascii')
            (dest / 'outputs/preview.png').unlink()
            self.assertEqual(verify(dest), ['MISMATCH data/plan.json', 'MISSING outputs/preview.png'])
            self.assertEqual(verify_outputs(dest, dest / 'outputs'), ['MISSING outputs/preview.png'])


if __name__ == '__main__':
    unittest.main()
