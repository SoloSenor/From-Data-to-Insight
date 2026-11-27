"""Audit synthetic independent, paired and batch-level comparisons."""
import argparse
from collections import defaultdict
import csv
import json
import math
from pathlib import Path
from statistics import mean

ARMS = ('control', 'treated')


def load(path):
    with Path(path).open(encoding='ascii', newline='') as handle:
        src = csv.DictReader(handle, strict=True)
        if src.fieldnames != ['block', 'unit', 'reading', 'arm', 'score']:
            raise ValueError('Unexpected CSV header')
        seen, units = set(), {}
        for row in src:
            if None in row or any(not v or v.strip() != v for v in row.values()):
                raise ValueError('Malformed row')
            b, u, r, a, y = (row[k] for k in src.fieldnames)
            score = float(y)
            if a not in ARMS or r in seen or not math.isfinite(score):
                raise ValueError('Invalid arm, score or duplicate reading')
            seen.add(r)
            unit = units.setdefault(u, (b, a, {}))
            if unit[:2] != (b, a):
                raise ValueError('Unit changes block or arm')
            unit[2][r] = score
    if not units:
        raise ValueError('Empty dataset')
    return units


def difference(control, treated):
    if not control or not treated:
        raise ValueError('Both arms are required')
    return mean(treated)-mean(control)


def audit(units):
    blocks = defaultdict(lambda: {arm: [] for arm in ARMS})
    columns = {arm: [] for arm in ARMS}
    readings = {arm: [] for arm in ARMS}
    for unit in sorted(units):
        b, a, values = units[unit]
        scores = [values[k] for k in sorted(values)]
        v = mean(scores)
        blocks[b][a].append(v)
        columns[a].append(v)
        readings[a].extend(scores)
    detail = []
    for b, arms in sorted(blocks.items()):
        c, t = (arms[a] for a in ARMS)
        detail.append(dict(block=b, control_units=len(c), treated_units=len(t),
                           difference=difference(c, t) if c and t else None))
    complete = [r['difference'] for r in detail if r['difference'] is not None]
    return dict(units=len(units), readings=sum(map(len, readings.values())),
                naive_reading_difference=difference(*(readings[a] for a in ARMS)),
                crude_unit_difference=difference(*(columns[a] for a in ARMS)),
                equal_block_difference=mean(complete) if len(complete)==len(detail) else None,
                blocks=detail)


def run(obs_path, trial_path, out):
    obs, trial = audit(load(obs_path)), audit(load(trial_path))
    if not all((r['control_units'], r['treated_units']) == (1, 1) for r in trial['blocks']):
        raise ValueError('Trial needs exactly one control and one treated unit in each block')
    if len(trial['blocks']) < 2:
        raise ValueError('Trial needs at least two blocks')
    report = dict(scope='Synthetic only; no operational or causal claim from these files',
                  observational=obs, randomized_block_demo=trial)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='ascii')
    with (out/'block-comparison.csv').open('w', encoding='ascii', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=['design','block','control_units','treated_units','difference'])
        writer.writeheader()
        for name, item in [('observational', obs), ('blocked_demo', trial)]:
            writer.writerows(dict(design=name, **row) for row in item['blocks'])
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    fig = Figure(figsize=(7.6, 3.4), layout='constrained')
    FigureCanvasAgg(fig)
    ax, bx = fig.subplots(1, 2)
    ax.bar(['Crude'], [obs['crude_unit_difference']], color='#9d592b')
    adjusted = obs['equal_block_difference']
    if adjusted is not None:
        ax.bar(['Equal block'], [adjusted], color='#24749f')
    else:
        ax.text(.98, .98, 'Equal block: unavailable', ha='right', va='top', transform=ax.transAxes)
    ax.set(title='Observational (descriptive)', ylabel='Treated minus control')
    bx.bar([r['block'] for r in trial['blocks']], [r['difference'] for r in trial['blocks']], color='#24749f')
    bx.axhline(trial['equal_block_difference'], color='#202830', linestyle='--', label='Pair mean')
    bx.legend()
    bx.set(title='Blocked design demo', xlabel='Pair')
    for plot in (ax,bx):
        plot.axhline(0, color='black', linewidth=.7)
    fig.savefig(out/'preview.png', dpi=130)
    return report


def main():
    parser = argparse.ArgumentParser(description='Synthetic study design audit')
    parser.add_argument('observational', type=Path)
    parser.add_argument('trial', type=Path)
    parser.add_argument('--out-dir', type=Path, required=True)
    args = parser.parse_args()
    report = run(args.observational, args.trial, args.out_dir)
    print('Pairs:', len(report['randomized_block_demo']['blocks']))


if __name__ == '__main__':
    main()
