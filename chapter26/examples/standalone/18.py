from time_audit.core import compare, read_monthly
r = compare(read_monthly('data/monthly.csv'), 'h1_median')
print(f"{r['value_2023']:.1f} -> {r['value_2024']:.1f}", r['direction'])
