from bootstrap_lab.core import load, resample, percentile
from statistics import mean
g = load('data/readings.csv')
print(percentile(resample(list(map(mean,g.values())))))
