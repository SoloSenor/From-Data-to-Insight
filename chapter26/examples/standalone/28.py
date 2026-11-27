from time_audit.core import SCENARIOS, compare, findings, read_monthly
x = read_monthly('data/monthly.csv')
r = findings([compare(x, key) for key in SCENARIOS])
print(r['h1_direction_status'], ','.join(r['observed_directions']))
