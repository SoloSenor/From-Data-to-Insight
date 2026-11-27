from pipeline_lab.core import load, split, fit, features, audit
rows = load('data/batches.csv')
a,b,c = split(rows)
m = fit(a)
y = m.predict([[8.,6.,'A']])
print(f'{y[0]:.3f}')
