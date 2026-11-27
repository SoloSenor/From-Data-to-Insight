from scipy.stats import binom
from probability_lab.core import read_groups
r = read_groups('data/group-histogram.csv')
delta = r[1]/sum(r.values()) - binom.pmf(1, 10, 0.116)
print(f'{100*delta:+.2f} percentage points')
