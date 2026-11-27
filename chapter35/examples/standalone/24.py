from scipy.stats import wilcoxon
r = wilcoxon([1,-2,3,4,5], method='exact')
print(r.statistic, r.pvalue)
