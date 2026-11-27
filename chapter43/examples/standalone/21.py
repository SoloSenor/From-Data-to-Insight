import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

m = metrics([4, 6], [6, 4])
print(m["bias"], m["mae"])
