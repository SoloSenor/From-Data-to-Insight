from pipeline_lab.core import load, split, fit, features, audit
rows = load('data/batches.csv')
a,b,c = split(rows)
m = fit(a)
p = m.named_steps['pre'].named_transformers_['cat']
print(p.transform([['C']])[0].tolist())
