"""Audit coverage, response, and sample design on a synthetic population."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
import csv
import json
import random
from statistics import fmean


@dataclass(frozen=True)
class Unit:
    unit_id: str
    stratum: str
    cluster: str
    event: int
    covered: int
    responded: int


def load(path):
    units, seen, cluster_strata = [], set(), {}
    with Path(path).open(encoding='ascii', newline='') as file:
        rows = csv.reader(file, strict=True)
        if next(rows, None) != ['unit_id', 'stratum', 'cluster', 'event', 'covered', 'responded']:
            raise ValueError('Invalid population header')
        for row in rows:
            if len(row) != 6:
                raise ValueError('Expected six fields')
            uid, stratum, cluster, *flags = row
            if not uid or uid in seen or stratum not in ('day', 'night') or not cluster:
                raise ValueError('Invalid or duplicate unit, stratum, or cluster')
            if any(x not in ('0', '1') for x in flags):
                raise ValueError('Expected binary flags')
            event, covered, responded = map(int, flags)
            if responded > covered:
                raise ValueError('Respondent must be covered')
            if cluster_strata.setdefault(cluster, stratum) != stratum:
                raise ValueError('Cluster crosses strata in this example')
            seen.add(uid)
            units.append(Unit(uid, stratum, cluster, event, covered, responded))
    if not units:
        raise ValueError('Empty population')
    return sorted(units, key=lambda r: r.unit_id)


def rate(rows):
    return fmean(r.event for r in rows)


def sample(rows, n, rng):
    if type(n) is not int or not 1 <= n <= len(rows):
        raise ValueError('Sample size must be between 1 and pool size')
    return rng.sample(list(rows), n)


def partition(rows, key):
    groups = defaultdict(list)
    for r in rows:
        groups[key(r)].append(r)
    return dict(sorted(groups.items()))


def weighted(sample_rows, counts):
    groups = partition(sample_rows, lambda r: r.stratum)
    if groups.keys() != counts.keys() or any(type(n) is not int or n < len(groups[k]) for k, n in counts.items()):
        raise ValueError('Need valid frame sizes and a sample from every stratum')
    if not counts:
        raise ValueError('Empty strata')
    return sum(counts[k]*rate(rows) for k, rows in groups.items())/sum(counts.values())


def run(source, output, seed=30):
    population = load(source)
    frame = [r for r in population if r.covered]
    usable = [r for r in frame if r.responded]
    if not frame or not usable:
        raise ValueError('Frame and respondent sets cannot be empty')
    strata = partition(frame, lambda r: r.stratum)
    clusters = partition(frame, lambda r: r.cluster)
    if strata.keys() != {'day', 'night'} or len(clusters) < 3 or len({len(v) for v in clusters.values()}) != 1:
        raise ValueError('Demo requires both strata and at least three equal-size clusters')
    if any(r.cluster in clusters and not r.covered for r in population):
        raise ValueError('Demo frame must include whole clusters')
    counts = Counter(r.stratum for r in frame)
    simple = sample(frame, 12, random.Random(seed))
    rng = random.Random(seed)
    strat = [r for rows in strata.values() for r in sample(rows, 6, rng)]
    selected = sample(sorted(clusters), 3, random.Random(seed))
    grouped = [r for k in selected for r in clusters[k]]

    def describe(rows):
        return dict(n=len(rows), events=sum(r.event for r in rows), rate=rate(rows))

    stages = {k: describe(v) for k, v in [('target', population), ('frame', frame), ('respondents', usable)]}
    result = dict(scope='Synthetic census benchmark; not evidence for operational use', seed=seed,
                  stages=stages,
                  gaps=dict(frame_minus_target=rate(frame)-rate(population),
                            respondents_minus_frame=rate(usable)-rate(frame),
                            respondents_minus_target=rate(usable)-rate(population)),
                  by_stratum={k: {s: describe(rows) for s, rows in partition(v, lambda r: r.stratum).items()}
                              for k, v in [('target', population), ('frame', frame), ('respondents', usable)]},
                  draws=dict(srs=describe(simple), stratified=describe(strat),
                             stratified_frame_weighted=weighted(strat, counts), cluster=describe(grouped),
                             selected_clusters=selected), frame_stratum_sizes=dict(sorted(counts.items())))
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    (output/'report.json').write_text(json.dumps(result, indent=2)+'\n', encoding='ascii')
    with (output/'stage-comparison.csv').open('w', encoding='ascii', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['stage', 'units', 'events', 'rate'])
        for key, row in stages.items():
            writer.writerow([key, row['n'], row['events'], row['rate']])
    plot(output/'preview.png', stages)
    return result


def plot(path, stages):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    fig = Figure(figsize=(7, 3.6), layout='constrained')
    FigureCanvasAgg(fig)
    ax = fig.subplots()
    labels = [f'{k.title()}\n(n={v["n"]})' for k, v in stages.items()]
    vals = [100*v['rate'] for v in stages.values()]
    bars = ax.bar(labels, vals, color=['#155e75', '#397d95', '#b45309'])
    ax.bar_label(bars, labels=[f'{v:g}%' for v in vals], padding=4)
    ax.set_ylim(0, max(vals)*1.28 if any(vals) else 1)
    ax.set(title='One synthetic population: coverage and response', ylabel='Event rate (%)')
    ax.set_axisbelow(True)
    ax.grid(axis='y', alpha=.22)
    fig.savefig(path, dpi=140)
