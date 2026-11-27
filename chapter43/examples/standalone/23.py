import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

for k, m in report["validation"].items():
    print(k, round(m["mae"], 3))
