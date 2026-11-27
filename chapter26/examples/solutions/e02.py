from time_audit.core import read_monthly
x = read_monthly('data/monthly.csv')
for m in x.index[x['strength_n'].isna()]:
    print(m, 'blank' if x.loc[m, 'recorded'] else 'absent')
