from scipy.stats import t
print([round(t.isf(.025, df), 3) for df in (5, 23, 99)])
