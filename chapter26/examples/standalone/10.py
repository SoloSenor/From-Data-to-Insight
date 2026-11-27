from time_audit.core import read_monthly, rolling_view
r = rolling_view(read_monthly('data/monthly.csv'))
print(f"{r.loc['2024-03', 'observed_mean_3m']:.1f} N")
