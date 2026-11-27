import numpy as np
from sklearn.tree import DecisionTreeClassifier
from ensemble_lab.core import (
    TRAIN, VALID, TEST, FEATURES, choose, gini, load, models, scores, study,
)
x, y = load('data/batches.csv')

def fit(name):
    return models()[name].fit(x[TRAIN], y[TRAIN])

print(round(1 - 0.2, 2))
