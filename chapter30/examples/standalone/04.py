from sampling_audit.core import load
rows = load('data/population.csv')
print(sum(r.covered for r in rows), sum(r.responded for r in rows))
