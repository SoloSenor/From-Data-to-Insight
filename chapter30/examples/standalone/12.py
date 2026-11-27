import random
from sampling_audit.core import load, partition, sample
rows = [r for r in load('data/population.csv') if r.covered]
g = partition(rows, lambda r: r.cluster)
keys = sample(list(g), 3, random.Random(30))
print(keys, sum(len(g[k]) for k in keys))
