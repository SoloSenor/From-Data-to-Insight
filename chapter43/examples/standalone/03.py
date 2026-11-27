import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

print((np.array([[8, 2], [9, 3]]) @ [3, 4] + 10).tolist())
