import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

m = report["test"]["all"]
print(*(round(m[k], 3) for k in ("mae", "rmse", "r2")))
