from eda_report.analysis import read_monthly
from eda_report.core import timeline_figure
f = timeline_figure(read_monthly('data/monthly.csv'))
print(f.data[2].name, f.data[2].line.dash, f.data[2].connectgaps)
