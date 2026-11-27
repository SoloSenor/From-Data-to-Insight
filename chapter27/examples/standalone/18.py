from eda_report.analysis import read_monthly
from eda_report.core import scenario_figure, scenario_rows
r = scenario_figure(scenario_rows(read_monthly('data/monthly.csv'))).data[0]
print(len(r.x), len(r.y), len(r.customdata))
