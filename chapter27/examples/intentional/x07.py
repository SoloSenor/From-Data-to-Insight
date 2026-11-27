from eda_report.analysis import read_monthly
from eda_report.core import scenario_rows
print(scenario_rows(read_monthly('data/monthly.csv'))[0]['direction'])
