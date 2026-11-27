from scipy.stats import chi2_contingency
r = chi2_contingency([[2,18],[7,13]], correction=False)
print(r.expected_freq.tolist())
