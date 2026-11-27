from scipy.stats import mannwhitneyu
print(mannwhitneyu([2,4,6],[1,3,5],method='exact').statistic)
