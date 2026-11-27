from time_audit.core import compare, read_monthly
r = compare(read_monthly('data/monthly.csv'), 'h1_exclude_flag')
print(r['used_2024'], f"{r['delta_n']:+.1f} N")
