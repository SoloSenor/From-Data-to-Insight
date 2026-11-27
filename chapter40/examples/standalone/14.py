from sklearn.base import clone
from pipeline_lab.core import load, split, fit, features, audit
rows = load('data/batches.csv')
a,b,c = split(rows)
m = fit(a)
print(hasattr(clone(m).named_steps['reg'],'coef_'))
