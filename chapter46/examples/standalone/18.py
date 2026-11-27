import numpy as np
from audit_lab.core import (
    FEATURES, REFERENCE, AUDIT, THRESHOLD, counts, fit_model,
    load, local_terms, permutation, study,
)
x, y, group = load('data/batches.csv')
xa, ya, ga = x[AUDIT], y[AUDIT], group[AUDIT]
model = fit_model(x, y)
p = model.predict_proba(xa)[:, 1]
pred = (p >= THRESHOLD).astype(int)

d = counts([0, 0, 1, 1, 1], [0, 1, 0, 0, 1])
print([d[k] for k in ("tn", "fp", "fn", "tp")])
