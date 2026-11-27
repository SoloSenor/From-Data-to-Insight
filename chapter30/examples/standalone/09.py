from collections import Counter
from sampling_audit.core import load
rows = load('data/population.csv')
print(dict(sorted(Counter(r.stratum for r in rows if r.covered).items())))
