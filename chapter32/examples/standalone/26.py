from bootstrap_lab.core import load, resample, percentile
g = load('data/readings.csv')
x = [v for b in g.values() for v in b]
print(percentile(resample(x)))
