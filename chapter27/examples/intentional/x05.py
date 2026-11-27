from eda_report.analysis import read_monthly
s = read_monthly('data/monthly.csv')['strength_n']
print(s.fillna(0).loc['2024-02'])
