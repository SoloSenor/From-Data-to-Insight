from scipy.stats import expon
print(f'{expon.sf(20/60, scale=1/3):.6f}')
