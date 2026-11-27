from time_audit.core import read_monthly
print(read_monthly('data/monthly.csv')['strength_kg'].mean())
