from scipy.stats import poisson
rate, hours = 2, 0.5
mu = rate*hours
print(f'{mu:.1f}', f'{poisson.pmf(0, mu):.6f}')
