from eda_report.analysis import read_monthly
from eda_report.core import scenario_figure, scenario_rows
rows = scenario_rows(read_monthly('data/monthly.csv'))
f = scenario_figure(rows)
print(list(f.data[0].customdata[0]))
