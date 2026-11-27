import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

print(*(round(report[k]["all"]["mae"], 3)
        for k in ("test", "baseline_test")))
