from time_audit.core import compare, read_monthly
r = compare(read_monthly('data/monthly.csv'), 'full_mean')
print(r['methods_2023'], r['methods_2024'], r['same_single_method'])
