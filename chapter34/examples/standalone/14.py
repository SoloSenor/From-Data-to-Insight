from scipy.stats import ttest_ind
out = ttest_ind([14, 15, 16, 19], [9, 12, 13], equal_var=False)
print(f't={out.statistic:.3f}, p={out.pvalue:.4f}')
