from eda_report.analysis import read_monthly
print(read_monthly('data/monthly.csv')['strength_kg'].count())
