from eda_report.analysis import read_monthly
from eda_report.core import month_labels
x = month_labels(read_monthly('data/monthly.csv'))
print(x[0], x[-1], len(x))
