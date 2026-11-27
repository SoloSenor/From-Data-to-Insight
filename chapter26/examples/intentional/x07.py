from time_audit.core import read_monthly
s = read_monthly('data/monthly.csv')['strength_n']
print(f"{s.dropna().diff().loc['2024-03']:.1f}")
