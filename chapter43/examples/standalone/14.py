import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

m = models()["lasso"].set_params(lasso__alpha=100).fit(x[:60], y[:60])
print(int(np.count_nonzero(m[-1].coef_)))
