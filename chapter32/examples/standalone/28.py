from bootstrap_lab.core import load, student
from statistics import mean
g = load('data/readings.csv')
lo, hi = student(list(map(mean,g.values())))
print(f'[{lo:.3f}, {hi:.3f}]')
