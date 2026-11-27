from scipy.stats import ttest_ind
ci = ttest_ind([9, 11, 13, 14], [4, 6, 7], equal_var=False).confidence_interval()
print(f'[{ci.low:.2f}, {ci.high:.2f}]')
