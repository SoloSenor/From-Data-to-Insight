from scipy.stats import ttest_rel
r = ttest_rel([11, 23, 26, 34], [10, 21, 27, 30])
print(f't={r.statistic:.3f}, p={r.pvalue:.4f}')
