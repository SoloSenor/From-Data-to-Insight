from scipy.stats import binom
d = binom(10, 0.2)
print(f'mean={d.mean():.2f}, var={d.var():.2f}')
