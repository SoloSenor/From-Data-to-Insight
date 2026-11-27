from scipy.stats import binom
from probability_lab.core import read_groups
r = read_groups('data/group-histogram.csv')
print(r[10], f'{binom.pmf(10, 10, 0.116):.2e}')
