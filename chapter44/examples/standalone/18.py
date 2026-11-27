import numpy as np
from classification_lab.core import decision_metrics, decisions, load, models
from classification_lab.core import positive_probability, ranking_metrics, study

days, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

print(ranking_metrics([0, 1, 0], [0.1, 0.8, 0.2])["roc_auc"])
