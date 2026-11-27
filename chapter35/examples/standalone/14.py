from scipy.stats import binomtest
lost, gained = 2, 8
print(f'{binomtest(gained,lost+gained,.5).pvalue:.4f}')
