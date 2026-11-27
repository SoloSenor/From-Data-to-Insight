from math import sqrt
from scipy.stats import norm
d = norm(loc=10, scale=sqrt(16))
print(f'{d.cdf(14)-d.cdf(6):.6f}')
