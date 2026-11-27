from scipy.stats import norm
d = norm(loc=0, scale=0.1)
print(f'density={d.pdf(0):.3f}, interval={d.cdf(.1)-d.cdf(-.1):.3f}')
