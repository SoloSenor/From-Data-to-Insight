from time_audit.core import SCENARIOS, compare, read_monthly
x = read_monthly('data/monthly.csv')
for key in SCENARIOS:
    r = compare(x, key)
    print(key, r['direction'], r['used_2024'])
