import numpy as np
from sklearn.tree import DecisionTreeClassifier
from ensemble_lab.core import (
    TRAIN, VALID, TEST, FEATURES, choose, gini, load, models, scores, study,
)
x, y = load('data/batches.csv')

def fit(name):
    return models()[name].fit(x[TRAIN], y[TRAIN])

r, names, rows = study("data/batches.csv")
a = np.array(rows)
print(names[0], round(scores(a[:, 1], a[:, 2])["ap"], 3))
