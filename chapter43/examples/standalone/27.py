import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

for k in ("shift_A", "shift_B"):
    m = report["test"][k]
    print(k, m["n"], round(m["mae"], 3))
