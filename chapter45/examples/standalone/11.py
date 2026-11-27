import numpy as np
from sklearn.tree import DecisionTreeClassifier
from ensemble_lab.core import (
    TRAIN, VALID, TEST, FEATURES, choose, gini, load, models, scores, study,
)
x, y = load('data/batches.csv')

def fit(name):
    return models()[name].fit(x[TRAIN], y[TRAIN])

for alpha in (0, 0.02):
    m = DecisionTreeClassifier(ccp_alpha=alpha, random_state=45)
    m.fit(x[TRAIN], y[TRAIN])
    print(alpha, m.get_n_leaves())
