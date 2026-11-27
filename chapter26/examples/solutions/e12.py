from time_audit.core import SCENARIOS, compare, findings, read_monthly
x = read_monthly('data/monthly.csv')
r = findings([compare(x, k) for k in SCENARIOS])
print(f"Coverage: {x['strength_n'].count()}/{len(x)} calendar months")
print('H1 direction:', r['h1_direction_status'])
print('Full-year same method:', r['full_year_method_comparable'])
