from time_audit.core import read_monthly
x = read_monthly('data/monthly.csv')
a, b = x.loc['2023-07'], x.loc['2024-07']
print(f"{b.strength_n - a.strength_n:+.1f} N", a.method, b.method)
