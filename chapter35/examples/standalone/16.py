from scipy.stats import f_oneway
r = f_oneway([8,9,10], [9,10,11], [12,13,14])
print(f'F={r.statistic:.3f}, p={r.pvalue:.4f}')
