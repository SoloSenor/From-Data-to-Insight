from predict_lab.core import load, split
tr, ev = split(load('data/batches.csv'), 26)
x, z = [r[2] for r in tr], [r[2] for r in ev]
print(min(x), max(x), min(z), max(z))
