from pipeline_lab.core import load, split, fit, features, audit
rows = load('data/batches.csv')
a,b,c = split(rows)
m = fit(a)
print([round(x,3) for x in audit(a,m)['learned_scale_means']])
