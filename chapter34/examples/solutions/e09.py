from scipy.stats import ttest_ind
print(round(ttest_ind([9,10,11], [2,4,5,10], equal_var=False).statistic, 3))
