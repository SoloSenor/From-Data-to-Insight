from pipeline_lab.core import load, split, fit, features, audit
rows = load('data/batches.csv')
a,b,c = split(rows)
m = fit(a)
for v in ('C',float('nan')):
    print(f'{m.predict([[8.,6.,v]])[0]:.3f}')
