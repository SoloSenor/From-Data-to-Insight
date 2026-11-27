from scipy.stats import ttest_ind
r = ttest_ind([9, 11, 13, 14], [4, 6, 7], equal_var=False)
print(f't={r.statistic:.3f}, p={r.pvalue:.4f}')
