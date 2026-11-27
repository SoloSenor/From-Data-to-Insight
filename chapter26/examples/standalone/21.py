from time_audit.core import compare, read_monthly
r = compare(read_monthly('data/monthly.csv'), 'h1_paired_mean')
print(r['used_2023'], r['used_2024'], f"{r['delta_n']:+.1f} N")
