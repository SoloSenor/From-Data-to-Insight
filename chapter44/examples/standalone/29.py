import numpy as np
from classification_lab.core import decision_metrics, decisions, load, models
from classification_lab.core import positive_probability, ranking_metrics, study

days, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

for k in ("selected", "default"):
    m = report["test"][k]
    print(k, m["accuracy"], m["cost"])
