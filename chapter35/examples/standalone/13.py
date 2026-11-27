from scipy.stats import chi2_contingency
r = chi2_contingency([[35,65],[50,50]], correction=False)
print(f'chi2={r.statistic:.3f}, p={r.pvalue:.4f}')
