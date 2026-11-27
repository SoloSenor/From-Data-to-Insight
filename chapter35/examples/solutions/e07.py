from scipy.stats import f_oneway
print(round(f_oneway([1,2,3],[2,3,4],[5,6,7]).statistic,3))
