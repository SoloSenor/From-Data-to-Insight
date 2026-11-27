from time_audit.core import read_monthly, rolling_view
r = rolling_view(read_monthly('data/monthly.csv'))
print('NA' if r['strict_same_method_mean_3m'].isna().loc['2024-03'] else 'known')
