import numpy as np
from sklearn.tree import DecisionTreeClassifier
from ensemble_lab.core import (
    TRAIN, VALID, TEST, FEATURES, choose, gini, load, models, scores, study,
)
x, y = load('data/batches.csv')

def fit(name):
    return models()[name].fit(x[TRAIN], y[TRAIN])

m = fit("boost")
a = x[540:541]
r = m.decision_function(a)[0]
print(round(1/(1+np.exp(-r)), 6), round(m.predict_proba(a)[0, 1], 6))
