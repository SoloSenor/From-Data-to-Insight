from time_audit.core import read_monthly
x = read_monthly('data/monthly.csv').loc['2024-01':'2024-06']
n = x['strength_n'].count()
print(f"calendar {n / len(x):.1%}", f"recorded {n / x['recorded'].sum():.1%}")
