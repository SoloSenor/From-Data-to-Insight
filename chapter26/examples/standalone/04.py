from time_audit.core import read_monthly
x = read_monthly('data/monthly.csv')
print(x.index[0], x.index[-1], len(x))
