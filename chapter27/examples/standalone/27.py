from eda_report.analysis import read_monthly
from eda_report.core import fmt_delta, scenario_rows
r = scenario_rows(read_monthly('data/monthly.csv'))
print('Mean:', fmt_delta(r[0]['delta_n']), 'N; median:', fmt_delta(r[1]['delta_n']), 'N')
