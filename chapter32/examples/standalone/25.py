from bootstrap_lab.core import load, resample
from statistics import mean
g = list(load('data/readings.csv').values())
for x in ([v for b in g for v in b], list(map(mean,g))):
    print(f'{resample(x).std(ddof=1):.3f}')
