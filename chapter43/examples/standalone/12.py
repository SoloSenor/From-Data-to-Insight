import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

m = models()["ridge"].fit(x[:60], y[:60])
print(round(m[0].mean_[0], 3))
