from bootstrap_lab.core import load
g = load('data/readings.csv')
print(len(g), sum(map(len, g.values())))
