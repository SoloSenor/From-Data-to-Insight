from collections import Counter
from eda_report.analysis import read_monthly
from eda_report.core import scenario_rows
c = Counter(r['direction'] for r in scenario_rows(read_monthly('data/monthly.csv')))
print('Up:', c['up'], 'Down:', c['down'])
