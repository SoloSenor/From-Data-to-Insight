from time_audit.core import read_monthly, rolling_view
r = rolling_view(read_monthly('data/monthly.csv'))
print(r.loc['2024-07':, 'strict_same_method_mean_3m'].first_valid_index())
