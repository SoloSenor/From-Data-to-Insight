from eda_report.analysis import compare, read_monthly
print(compare(read_monthly('data/monthly.csv'), 'the_best'))
