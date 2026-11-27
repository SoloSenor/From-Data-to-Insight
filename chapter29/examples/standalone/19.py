from scipy.stats import binom
d = binom(10, 0.2)
print(f'{d.cdf(4)-d.cdf(1):.6f}')
