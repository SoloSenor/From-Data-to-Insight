from time_audit.core import read_monthly
s = read_monthly('data/monthly.csv')['strength_n'].dropna()
print(s.loc['2024-02':'2024-02'].iloc[0])
