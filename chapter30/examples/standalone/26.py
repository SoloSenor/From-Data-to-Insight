from sampling_audit.core import load, partition
p = partition(load('data/population.csv'), lambda r: r.stratum)
print({k: sum(r.covered for r in v)/len(v) for k, v in p.items()})
