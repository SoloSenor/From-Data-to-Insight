from time_audit.core import compare, read_monthly
x = read_monthly('data/monthly.csv')
for k in ['h1_mean', 'full_mean']:
    print(k, compare(x, k)['same_single_method'])
