from collections import Counter
from time_audit.core import SCENARIOS, compare, read_monthly
x = read_monthly('data/monthly.csv')
c = Counter(compare(x, k)['direction'] for k in SCENARIOS if k.startswith('h1_'))
print('up', c['up'], 'down', c['down'])
