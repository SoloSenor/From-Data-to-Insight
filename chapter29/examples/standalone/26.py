from scipy.stats import expon
print(f'{expon.sf(0.5, scale=1/2):.6f}')
