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

r, _ = study("data/batches.csv")
d = r["permutation"]
print(round(d["a_pair"]["mean"], 3),
      round(d["sensor_a"]["mean"] + d["proxy_a"]["mean"], 3))
