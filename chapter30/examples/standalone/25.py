from sampling_audit.core import load, partition, rate
p = partition(load('data/population.csv'), lambda r: r.stratum)
print({k: (len(v), rate(v)) for k, v in p.items()})
