import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

m = models()["ridge"].fit(x[:78], y[:78])
print(round(m[-1].coef_[0] / m[0].scale_[0], 3))
