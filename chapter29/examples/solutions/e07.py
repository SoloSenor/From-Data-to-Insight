from scipy.stats import binom
d = binom(4, 0.25)
print(f'{d.cdf(3)-d.cdf(0):.6f}')
