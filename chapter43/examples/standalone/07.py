import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

print(gradient([[1], [2]], [2, 4], [0.0], 0.0)[1].tolist())
