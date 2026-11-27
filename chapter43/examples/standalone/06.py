import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

print(float(gradient([[1], [2]], [2, 4], [0.0], 0.0)[0]))
