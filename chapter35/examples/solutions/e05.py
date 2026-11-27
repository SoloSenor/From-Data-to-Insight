from scipy.stats import fisher_exact
print(round(fisher_exact([[1,8],[4,5]]).pvalue,4))
