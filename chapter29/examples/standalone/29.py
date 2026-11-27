from scipy.stats import binom
from probability_lab.core import read_groups
r = read_groups('data/group-histogram.csv')
print(f'observed={r[1]/sum(r.values()):.4f}')
print(f'model={binom.pmf(1, 10, 0.116):.4f}')
