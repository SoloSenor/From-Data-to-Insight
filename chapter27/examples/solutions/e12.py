from eda_report.analysis import read_monthly
from eda_report.core import fmt_delta, report_status, scenario_rows
r = scenario_rows(read_monthly('data/monthly.csv'))
print('Observation: H1 mean change', fmt_delta(r[0]['delta_n']), 'N')
print('Interpretation:', report_status(r))
print('Next check: verify the flagged month and recover missing data')
