from eda_report.analysis import read_monthly
x = read_monthly('data/monthly.csv')
print(x.loc['2024-07':].dropna(subset=['strength_n']).index[0])
