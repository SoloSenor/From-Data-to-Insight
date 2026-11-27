from pipeline_lab.core import load, split, fit, features, audit
rows = load('data/batches.csv')
a,b,c = split(rows)
m = fit(a)
p = m.named_steps['pre']
print(p.transform(features(a)).shape)
print(p.transform(features(c)).shape)
