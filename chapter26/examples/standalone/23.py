from time_audit.core import compare, read_monthly
x = read_monthly('data/monthly.csv')
for k in ['q1_mean', 'q2_mean', 'q2_median']:
    r = compare(x, k)
    print(k, r['used_2024'], f"{r['delta_n']:+.1f} N")
