from time_audit.core import read_monthly
x = read_monthly('data/monthly.csv')
print(x.index.min(), x.index.max(), len(x))
