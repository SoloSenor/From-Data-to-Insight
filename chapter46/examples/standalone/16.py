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

d = permutation(model, xa, ya, (0, 1))
print(len(d["drops"]), round(d["sd"], 3))
