from bootstrap_lab.core import load
g = load('data/readings.csv')
print(sum(map(len, g.values())))
