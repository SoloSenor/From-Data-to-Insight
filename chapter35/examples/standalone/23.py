from scipy.stats import mannwhitneyu
r = mannwhitneyu([1,3,5], [2,4,6], method='exact')
print(r.statistic, round(r.pvalue,3))
