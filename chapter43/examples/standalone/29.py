import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

r = max(rows, key=lambda row: abs(row[6]))
print(r[0], r[3], round(r[6], 3))
