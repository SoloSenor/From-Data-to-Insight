from eda_report.analysis import read_monthly
from eda_report.core import timeline_figure
f = timeline_figure(read_monthly('data/monthly.csv'))
print(f.layout.shapes[0].x0, f.layout.shapes[0].line.dash)
