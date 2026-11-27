import numpy as np
from sklearn.tree import DecisionTreeClassifier
from ensemble_lab.core import (
    TRAIN, VALID, TEST, FEATURES, choose, gini, load, models, scores, study,
)
x, y = load('data/batches.csv')

def fit(name):
    return models()[name].fit(x[TRAIN], y[TRAIN])

m = fit("tree_full")
for s in (TRAIN, VALID):
    print(round(scores(y[s], m.predict_proba(x[s])[:, 1])["ap"], 3))
