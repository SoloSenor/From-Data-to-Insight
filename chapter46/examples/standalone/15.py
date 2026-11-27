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

i = np.random.default_rng(46).permutation(len(xa))
a = np.corrcoef(xa[:, :2].T)[0, 1]
b = np.corrcoef(xa[i, :2].T)[0, 1]
print(bool(np.isclose(a, b)))
