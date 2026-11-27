from sampling_audit.core import load
print(sum(r.event for r in load('data/population.csv') if r.covered and not r.responded))
