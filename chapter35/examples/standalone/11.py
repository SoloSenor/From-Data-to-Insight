from scipy.stats import fisher_exact
r = fisher_exact([[2,18],[7,13]])
print(f'odds_ratio={r.statistic:.3f}, p={r.pvalue:.4f}')
