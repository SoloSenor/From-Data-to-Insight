from time_audit.core import read_monthly
s = read_monthly('data/monthly.csv')['strength_n']
print('NA' if s.diff().isna().loc['2024-03'] else 'known')
