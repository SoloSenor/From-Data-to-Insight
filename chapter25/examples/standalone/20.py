from math import isclose
from mix_audit.core import read_data, summarize, decompose
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
d = decompose(s)
x = d['within_shift_n'] + d['composition_at_current_means_n']
print(isclose(x, d['observed_change_n'], abs_tol=1e-12))
