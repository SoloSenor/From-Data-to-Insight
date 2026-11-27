import numpy as np
from classification_lab.core import decision_metrics, decisions, load, models
from classification_lab.core import positive_probability, ranking_metrics, study

days, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

for m in report["validation_grid"]:
    if m["threshold"] in (0.15, 0.25, 0.50):
        print(m["threshold"], m["fn"], m["cost"])
