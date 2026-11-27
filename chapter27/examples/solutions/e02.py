from eda_report.analysis import read_monthly
x = read_monthly('data/monthly.csv')
print(f'{x.strength_n.count()}/{len(x)} calendar months measured')
