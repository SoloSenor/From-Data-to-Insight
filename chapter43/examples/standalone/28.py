import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

print(sum(r[3] == "outside" and r[6] > 0 for r in rows))
