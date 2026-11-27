from statistics import mean
from predict_lab.core import load, split
for group in split(load('data/batches.csv'),26):
    print(f'{mean([r[3] for r in group]):.2f}')
