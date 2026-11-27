from time_audit.core import read_monthly
x = read_monthly('data/monthly.csv')
for y in [2023, 2024]:
    q = x.loc[f'{y}-07':f'{y}-09']
    print(y, q['method'].iloc[0], f"{q['strength_n'].mean():.1f} N")
