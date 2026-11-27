from time_audit.core import read_monthly
x = read_monthly('data/monthly.csv')
mask = x['recorded'] & x['strength_n'].isna()
print(','.join(map(str, x.index[mask])))
