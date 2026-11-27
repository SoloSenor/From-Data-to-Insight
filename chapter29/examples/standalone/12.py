from scipy.stats import bernoulli
x = bernoulli(0.2)
print(x.pmf([0, 1]).round(3).tolist(), x.mean())
