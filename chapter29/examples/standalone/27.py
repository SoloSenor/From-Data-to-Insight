from math import isclose
from scipy.stats import expon, poisson
rate, t = 2, 0.5
print(isclose(poisson.pmf(0, rate*t), expon.sf(t, scale=1/rate)))
