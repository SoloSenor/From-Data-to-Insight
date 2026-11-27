from pipeline_lab.core import load, split, fit, features, audit
rows = load('data/batches.csv')
a,b,c = split(rows)
m = fit(a)
r = audit(c,m)
print(r['category_missing'],r['category_unseen'])
