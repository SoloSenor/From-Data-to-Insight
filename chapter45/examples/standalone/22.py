import numpy as np
from sklearn.tree import DecisionTreeClassifier
from ensemble_lab.core import (
    TRAIN, VALID, TEST, FEATURES, choose, gini, load, models, scores, study,
)
x, y = load('data/batches.csv')

def fit(name):
    return models()[name].fit(x[TRAIN], y[TRAIN])

m = fit("boost")
for i, p in enumerate(m.staged_predict_proba(x[VALID]), 1):
    if i in (1, 20, 120):
        print(i, round(scores(y[VALID], p[:, 1])["ap"], 3))
