from pipeline_lab.core import load, split, fit, features, audit
rows = load('data/batches.csv')
a,b,c = split(rows)
m = fit(a)
print(sorted({r[4] for r in c if isinstance(r[4],str)} - {r[4] for r in a if isinstance(r[4],str)}))
