import random
from sampling_audit.core import load, partition, sample, rate, weighted
p = partition([r for r in load('data/population.csv') if r.covered], lambda r: r.stratum)
rng = random.Random(30)
x = [r for rows in p.values() for r in sample(rows, 6, rng)]
print(f'{rate(x):.3f}', f'{weighted(x, {k:len(v) for k,v in p.items()}):.3f}')
