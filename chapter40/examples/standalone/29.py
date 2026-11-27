from pipeline_lab.core import load, split, fit, features, audit
rows = load('data/batches.csv')
a,b,c = split(rows)
m = fit(a)
print(m.n_features_in_,features(c).shape[1])
