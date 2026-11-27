from time_audit.core import read_monthly
x = read_monthly('data/monthly.csv')
for y, z in x.groupby(x.index.year):
    print(y, len(z), z['recorded'].sum(), z['strength_n'].count())
