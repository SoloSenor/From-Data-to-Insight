import random
from sampling_audit.core import load, partition, sample
rows = [r for r in load('data/population.csv') if r.covered]
parts = partition(rows, lambda r: r.stratum)
rng = random.Random(30)
print({k: len(sample(v, 6, rng)) for k, v in parts.items()})
