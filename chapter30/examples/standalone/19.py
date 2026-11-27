from sampling_audit.core import load
rows = [r for r in load('data/population.csv') if r.covered]
print(sorted({r.stratum for r in rows[:12]}))
