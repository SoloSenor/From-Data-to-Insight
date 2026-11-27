import numpy as np
from classification_lab.core import decision_metrics, decisions, load, models
from classification_lab.core import positive_probability, ranking_metrics, study

days, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

m = models()["knn_scaled"].fit(x[:200], y[:200])
print(m[0].scale_.round(3).tolist())
