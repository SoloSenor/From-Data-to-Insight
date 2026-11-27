from sampling_audit.core import load, partition
p = partition([r for r in load('data/population.csv') if r.covered], lambda r: r.stratum)
print({k: sum(r.responded for r in v)/len(v) for k, v in p.items()})
