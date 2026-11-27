import numpy as np
from sklearn.tree import DecisionTreeClassifier
from ensemble_lab.core import (
    TRAIN, VALID, TEST, FEATURES, choose, gini, load, models, scores, study,
)
x, y = load('data/batches.csv')

def fit(name):
    return models()[name].fit(x[TRAIN], y[TRAIN])

parent = gini([0, 0, 0, 0, 1, 1, 1, 1])
children = 0.25*gini([0, 0]) + 0.75*gini([0, 0, 1, 1, 1, 1])
print(round(parent - children, 3))
