import numpy as np
from sklearn.tree import DecisionTreeClassifier
from ensemble_lab.core import (
    TRAIN, VALID, TEST, FEATURES, choose, gini, load, models, scores, study,
)
x, y = load('data/batches.csv')

def fit(name):
    return models()[name].fit(x[TRAIN], y[TRAIN])

m = fit("forest")
a = x[540:541]
p = np.mean([t.predict_proba(a)[0, 1] for t in m.estimators_])
print(round(p, 6), round(m.predict_proba(a)[0, 1], 6))
