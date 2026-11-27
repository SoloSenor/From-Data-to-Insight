from scipy.stats import ttest_ind
print(round(ttest_ind([7,8,11], [3,4,7,9], equal_var=False).df,3))
