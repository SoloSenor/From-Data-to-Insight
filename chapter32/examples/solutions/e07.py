from statistics import mean
from bootstrap_lab.core import load
x = list(map(mean, load('data/readings.csv').values()))
print(f'{mean(x):.3f}', f'{mean(x[:-1]):.3f}')
