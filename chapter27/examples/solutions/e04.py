from eda_report.analysis import read_monthly
from eda_report.core import timeline_figure
r = timeline_figure(read_monthly('data/monthly.csv')).data[0]
print('break' if r.y[list(r.x).index('2024-07-01')] is None else 'connected')
