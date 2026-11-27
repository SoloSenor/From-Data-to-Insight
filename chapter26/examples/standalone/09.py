from time_audit.core import read_monthly, rolling_view
r = rolling_view(read_monthly('data/monthly.csv'))
print(int(r.loc['2024-03', 'observed_count_3m']), 'of 3')
