from scipy.stats import binomtest
print(binomtest(380,1000,.5).pvalue < .001)
