from pipeline_lab.core import load, split, fit, features, audit
rows = load('data/batches.csv')
a,b,c = split(rows)
m = fit(a)
x = audit(a,m)
m.predict(features(c))
print(x == audit(a,m))
