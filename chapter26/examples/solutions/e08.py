from time_audit.core import compare, read_monthly
x = read_monthly('data/monthly.csv')
for k in ['q1_mean', 'q2_mean']:
    print(k, compare(x, k)['direction'])
