from pipeline_lab.core import load, split, fit, features, audit
rows = load('data/batches.csv')
a,b,c = split(rows)
m = fit(a)
pre = m.named_steps['pre']
print(pre.get_feature_names_out().tolist())
