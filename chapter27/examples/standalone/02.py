from eda_report.analysis import read_monthly
x = read_monthly('data/monthly.csv')
print('Calendar, records, measured:', len(x), x.recorded.sum(), x.strength_n.count())
