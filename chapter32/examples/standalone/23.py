from statistics import mean
from bootstrap_lab.core import load
g = list(load('data/readings.csv').values())
print(mean([v for b in g for v in b]), mean(map(mean, g)))
