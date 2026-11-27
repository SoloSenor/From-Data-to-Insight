import numpy as np
from sklearn.tree import DecisionTreeClassifier
from ensemble_lab.core import (
    TRAIN, VALID, TEST, FEATURES, choose, gini, load, models, scores, study,
)
x, y = load('data/batches.csv')

def fit(name):
    return models()[name].fit(x[TRAIN], y[TRAIN])

m = fit("boost")
last = list(m.staged_predict_proba(x[540:541]))[-1]
print(bool(np.allclose(last, m.predict_proba(x[540:541]))))
