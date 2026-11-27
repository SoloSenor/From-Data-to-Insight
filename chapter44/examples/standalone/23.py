import numpy as np
from classification_lab.core import decision_metrics, decisions, load, models
from classification_lab.core import positive_probability, ranking_metrics, study

days, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

m = report["test_ranking"]
print(round(m["roc_auc"], 3), round(m["average_precision"], 3))
