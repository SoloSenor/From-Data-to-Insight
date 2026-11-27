from scipy.stats import norm
d = norm(loc=50, scale=2)
print(f'{d.cdf(52)-d.cdf(48):.6f}')
print(f'{norm.cdf(1)-norm.cdf(-1):.6f}')
