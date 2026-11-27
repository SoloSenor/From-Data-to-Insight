from scipy.stats import ttest_rel, ttest_1samp
ref, new = [9, 11, 12, 15], [10, 13, 11, 17]
d = [b-a for a,b in zip(ref, new, strict=True)]
print(abs(ttest_rel(new, ref).pvalue-ttest_1samp(d, 0).pvalue) < 1e-12)
