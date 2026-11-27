"""Compare simulated at-least-one probabilities with exact model values."""
import csv
import json
import math
from pathlib import Path

import numpy as np


def count_arg(n, name, minimum=1):
    if type(n) is not int or n < minimum:
        raise ValueError(f'{name} must be an integer >= {minimum}')
    return n


def probability(p):
    if isinstance(p, bool) or not isinstance(p, (int, float)) or not 0 <= p <= 1:
        raise ValueError('p must be a finite number between 0 and 1')
    return float(p)


def exact(p, throws):
    p = probability(p)
    throws = count_arg(throws, 'throws')
    # Stable even when p is too small for 1 - p to differ from 1.
    return 1.0 if p == 1 else -math.expm1(throws * math.log1p(-p)) + 0.0


def simulate(rng, p, throws, runs):
    p = probability(p)
    throws = count_arg(throws, 'throws')
    runs = count_arg(runs, 'runs')
    if runs * throws > 2_000_000:
        raise ValueError('Simulation exceeds 2000000 simulated throws')
    draws = rng.random((runs, throws))
    return np.any(draws < p, axis=1)


def read_scenarios(path):
    with Path(path).open(encoding='ascii', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ['model', 'p_event', 'n_runs', 'snapshot']:
            raise ValueError('Invalid scenario header')
        rows = {}
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError('Invalid scenario row width')
            key = row['model']
            if not key or key in rows or not row['snapshot']:
                raise ValueError('Missing or duplicate scenario name or snapshot')
            rows[key] = (probability(float(row['p_event'])),
                         count_arg(int(row['n_runs']), 'n_runs'), row['snapshot'])
        if not rows:
            raise ValueError('No scenarios')
    return rows


def compare(path, out, seed=2024, throws=4):
    path, out = Path(path), Path(out)
    seed = count_arg(seed, 'seed', 0)
    throws = count_arg(throws, 'throws')
    scenarios = read_scenarios(path)
    names = sorted(scenarios)
    children = np.random.SeedSequence(seed).spawn(len(names))
    rows = []
    for name, child in zip(names, children):
        p, runs, snapshot = scenarios[name]
        rng = np.random.Generator(np.random.PCG64(child))
        hits = int(simulate(rng, p, throws, runs).sum())
        q = exact(p, throws)
        estimate = hits / runs
        rows.append(dict(model=name, snapshot=snapshot, per_throw_p=p, trials=runs,
                         hits=hits, estimate=estimate, exact=q, delta=estimate-q,
                         mc_se=math.sqrt(q * (1-q) / runs), stream=child.spawn_key[0]))
    out.mkdir(parents=True, exist_ok=True)
    result = dict(seed=seed, numpy=np.__version__, bit_generator='PCG64', throws=throws,
                  event='at least one success in independent throws',
                  scope='synthetic model; not empirical or for industrial decisions', rows=rows)
    (out/'report.json').write_text(json.dumps(result, indent=2) + '\n', encoding='ascii')
    with (out/'report.csv').open('w', encoding='ascii', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    plot(out/'preview.png', rows)
    return result


def plot(path, rows):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    fig = Figure(figsize=(7.8, 3.5), layout='constrained')
    FigureCanvasAgg(fig)
    ax = fig.subplots()
    labels = [r['model'] for r in rows]
    y = np.arange(len(rows))
    ax.scatter([r['exact'] for r in rows], y+.12, marker='x', s=80, label='Exact model')
    ax.errorbar([r['estimate'] for r in rows], y-.12,
                xerr=[2*r['mc_se'] for r in rows], fmt='o', capsize=4,
                label='Estimate +/- 2 model MC SE')
    ax.set_yticks(y, labels)
    ax.set(xlim=(-.03, 1.03), xlabel='Probability', title='At least one success: simulation vs exact')
    ax.grid(axis='x', alpha=.25)
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1.14), ncols=2)
    fig.savefig(path, dpi=135)
