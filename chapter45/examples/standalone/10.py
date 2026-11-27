import numpy as np
from sklearn.tree import DecisionTreeClassifier
from ensemble_lab.core import (
    TRAIN, VALID, TEST, FEATURES, choose, gini, load, models, scores, study,
)
x, y = load('data/batches.csv')

def fit(name):
    return models()[name].fit(x[TRAIN], y[TRAIN])

m = fit("tree3")
a = x[540:541]
mask = m.apply(x[TRAIN]) == m.apply(a)[0]
print(round(y[TRAIN][mask].mean(), 3),
      round(m.predict_proba(a)[0, 1], 3))
