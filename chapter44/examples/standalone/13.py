import numpy as np
from classification_lab.core import decision_metrics, decisions, load, models
from classification_lab.core import positive_probability, ranking_metrics, study

days, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

m = decision_metrics([0, 0, 1, 1], [0, 1, 0, 1])
print(*(m[k] for k in ("tn", "fp", "fn", "tp")))
