from time_audit.core import read_monthly
x = read_monthly('data/monthly.csv')
for month, row in x.loc[x['flagged']].iterrows():
    print(month, f'{row.strength_n:.0f} N')
