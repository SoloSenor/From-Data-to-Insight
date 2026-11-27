import numpy as np
from regression_lab.core import gradient, load, metrics, models, study

days, shift, x, y = load("data/batches.csv")
report, rows = study("data/batches.csv")

def loss(w):
    return gradient([[1], [2]], [2, 4], [w], 0.0)[0]
h = 1e-5
print(round((loss(h) - loss(-h)) / (2*h), 4))
