from scipy.stats import binomtest
print(f'{binomtest(440, 1000, .5).pvalue:.5f}')
