from time_audit.core import read_monthly
s = read_monthly('data/monthly.csv')['strength_n']
print(s.fillna(0).loc['2024-02'])
