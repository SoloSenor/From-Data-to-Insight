from scipy.stats import permutation_test
from statistics import mean
r = permutation_test(([1,2,3],[4,5,6]), lambda a,b: abs(mean(a)-mean(b)),
                     n_resamples=100, alternative='greater')
print(len(r.null_distribution), round(r.pvalue,3))
