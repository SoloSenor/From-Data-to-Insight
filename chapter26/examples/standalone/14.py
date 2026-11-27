from time_audit.core import read_monthly
s = read_monthly('data/monthly.csv')['strength_n']
print(f"{s.diff().loc['2024-07']:+.1f} N")
