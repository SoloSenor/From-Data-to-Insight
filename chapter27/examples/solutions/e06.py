from eda_report.analysis import read_monthly
from eda_report.core import scenario_figure, scenario_rows
f = scenario_figure(scenario_rows(read_monthly('data/monthly.csv')))
print('Reference:', f.layout.shapes[0].y0)
