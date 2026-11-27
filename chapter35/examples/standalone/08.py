from scipy.stats import ttest_rel, ttest_1samp
a, b = [11, 23, 26, 34], [10, 21, 27, 30]
print(abs(ttest_rel(a,b).pvalue-ttest_1samp([x-y for x,y in zip(a,b)], 0).pvalue)<1e-12)
