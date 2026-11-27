from scipy.stats import norm
print(f'complement={1-norm.cdf(10):.2e}, sf={norm.sf(10):.2e}')
