from time_audit.core import read_monthly
x = read_monthly('data/monthly.csv')
print(','.join(map(str, x.index[~x['recorded']])))
