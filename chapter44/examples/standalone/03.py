import numpy as np
from classification_lab.core import decision_metrics, decisions, load, models
from classification_lab.core import positive_probability, ranking_metrics, study

days, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

print((1 / (1 + np.exp(-np.array([-2, 2])))).round(3).tolist())
