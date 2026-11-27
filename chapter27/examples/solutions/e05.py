from eda_report.analysis import read_monthly
from eda_report.core import fmt_delta, scenario_rows
for r in scenario_rows(read_monthly('data/monthly.csv'))[:2]:
    print(r['scenario'], fmt_delta(r['delta_n']), 'N')
