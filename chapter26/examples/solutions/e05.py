from time_audit.core import compare, read_monthly
x = read_monthly('data/monthly.csv')
for key in ['h1_mean', 'h1_median']:
    print(key, f"{compare(x, key)['delta_n']:+.1f}")
