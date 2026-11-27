from time_audit.core import compare, read_monthly
x = read_monthly('data/monthly.csv')
a, b = (compare(x, k)['delta_n'] for k in ['h1_mean', 'h1_exclude_flag'])
print(f'{b - a:+.1f} N')
