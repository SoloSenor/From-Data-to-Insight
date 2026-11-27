from scipy.stats import t
print(f'{2*t.sf(abs(-2.5), df=12):.4f}')
