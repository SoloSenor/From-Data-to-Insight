from time_audit.core import read_monthly, rolling_view
r = rolling_view(read_monthly('data/monthly.csv')).loc['2024-07']
print(int(r['observed_count_3m']))
print('NA' if r.isna()['strict_same_method_mean_3m'] else 'known')
