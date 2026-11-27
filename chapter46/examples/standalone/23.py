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

stats = [counts(ya[ga == g], pred[ga == g]) for g in sorted(set(ga))]
print(sum(d["fn"] for d in stats), sum(d["positives"] for d in stats))
print(round(counts(ya, pred)["fnr"], 3))
