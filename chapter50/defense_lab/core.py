"""Analyze a synthetic case under a written decision rule."""
import json
from math import isfinite
from pathlib import Path

from report_lab.core import load, study
from release_lab.core import exact_keys

PLAN_KEYS = {'design', 'pilot_margin_pp', 'extra_after_b_rechecks', 'seed', 'repeats'}


def read_plan(path):
    plan = json.loads(Path(path).read_text(encoding='ascii'), object_pairs_hook=exact_keys)
    if not isinstance(plan, dict) or set(plan) != PLAN_KEYS or plan['design'] != 'synthetic':
        raise ValueError('Invalid plan schema')
    margin = plan['pilot_margin_pp']
    if (type(margin) not in (int, float) or not 0 < margin <= 100 or not isfinite(margin)):
        raise ValueError('Invalid margin')
    for key in ('seed', 'repeats', 'extra_after_b_rechecks'):
        if type(plan[key]) is not int or plan[key] < 0:
            raise ValueError(f'Invalid {key}')
    if not 1000 <= plan['repeats'] <= 200000:
        raise ValueError('Invalid repeat count')
    return plan


def pilot_gate(main_upper, stress_upper, margin):
    cutoff = -margin
    if not all(isfinite(x) for x in (main_upper, stress_upper, margin)) or margin <= 0:
        raise ValueError('Invalid pilot gate input')
    return ('review_pilot_design' if max(main_upper, stress_upper) <= cutoff
            else 'retain_current_control')


def analyze(input_path, plan_path):
    cells = load(input_path)
    plan = read_plan(plan_path)
    n, x = cells['after', 'B']
    extra = plan['extra_after_b_rechecks']
    if x + extra > n:
        raise ValueError('Stress count exceeds denominator')
    primary = study(cells, repeats=plan['repeats'], seed=plan['seed'])
    scenario = {**cells, ('after', 'B'): (n, x + extra)}
    stress = study(scenario, repeats=plan['repeats'], seed=plan['seed'])
    by_group = {}
    for group in primary['groups']:
        n0, x0 = cells['before', group]
        n1, x1 = cells['after', group]
        by_group[group] = 100 * (x1/n1 - x0/n0)
    interval = primary['fixed_change_interval_pp']
    stress_interval = stress['fixed_change_interval_pp']
    margin = plan['pilot_margin_pp']
    return {
        'design': 'synthetic', 'plan': plan, 'primary': primary,
        'group_changes_pp': by_group,
        'sensitivity': {
            'equal_mix_change_pp': sum(by_group.values()) / len(by_group),
            'stress_change_pp': stress['fixed_mix_change_pp'],
            'stress_interval_pp': stress_interval,
        },
        'decision': {'cutoff_pp': -margin,
                     'primary_upper_passes': interval[1] <= -margin,
                     'stress_upper_passes': stress_interval[1] <= -margin,
                     'recommendation': pilot_gate(interval[1], stress_interval[1], margin),
                     'pilot_authorized': False, 'release_authorized': False},
    }
