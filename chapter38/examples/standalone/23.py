from predict_lab.core import load, split
from statistics import median
train, test = split(load('data/batches.csv'), 26)
print(median([r[3] for r in train]))
