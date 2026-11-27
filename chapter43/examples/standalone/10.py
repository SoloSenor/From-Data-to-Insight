import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

a, b, c = gradient([[1], [2]], [2, 4], [0.0], 0.0)
print(float(gradient([[1], [2]], [2, 4], -2*b, -2*c)[0]))
