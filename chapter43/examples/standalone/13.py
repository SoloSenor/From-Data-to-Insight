import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

for k in ("ols", "ridge"):
    m = models()[k].fit(x[:60], y[:60])
    print(k, round(np.linalg.norm(m[-1].coef_), 3))
