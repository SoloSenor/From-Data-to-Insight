from pipeline_lab.core import load, split, fit, features, audit
rows = load('data/batches.csv')
a,b,c = split(rows)
m = fit(a)
print(audit(a,m)['learned_categories'])
