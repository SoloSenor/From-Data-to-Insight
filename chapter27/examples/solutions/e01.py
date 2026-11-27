from eda_report.analysis import read_monthly
from eda_report.core import report_status, scenario_rows
print(report_status(scenario_rows(read_monthly('data/monthly.csv'))))
