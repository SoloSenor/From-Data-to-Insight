from scipy.stats import poisson
print(f'{poisson.pmf(0, 3*(20/60)):.6f}')
