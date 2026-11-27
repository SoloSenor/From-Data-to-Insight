from time_audit.core import compare, read_monthly
r = compare(read_monthly('data/monthly.csv'), 'h1_mean')
print(r['expected_2024'], r['recorded_2024'], r['used_2024'])
