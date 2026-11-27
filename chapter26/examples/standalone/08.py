from time_audit.core import read_monthly
s = read_monthly('data/monthly.csv')['strength_n'].dropna()
print(f"{s.diff().loc['2024-03']:+.1f} N over 2 months")
