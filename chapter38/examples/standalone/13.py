from predict_lab.core import split, load
rows = load('data/batches.csv')
a, b = split(rows, 26)
print(len(rows) - len(a) - len(b))
