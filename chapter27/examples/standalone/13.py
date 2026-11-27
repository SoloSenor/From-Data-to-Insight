from eda_report.analysis import read_monthly
from eda_report.core import timeline_figure
trace = timeline_figure(read_monthly('data/monthly.csv')).data[3]
print(trace.name, trace.marker.symbol, tuple(trace.y))
