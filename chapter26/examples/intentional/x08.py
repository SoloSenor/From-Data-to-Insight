from time_audit.core import compare, read_monthly
r = compare(read_monthly('data/monthly.csv'), 'full_mean')
print(int(r['used_2023'] > 0 and r['used_2024'] > 0))
