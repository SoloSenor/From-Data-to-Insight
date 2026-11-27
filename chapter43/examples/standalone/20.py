import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

m = metrics([3, 3], [3, 4])
print(m["mae"], m["r2"])
