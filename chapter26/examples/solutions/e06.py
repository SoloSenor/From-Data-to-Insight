from time_audit.core import read_monthly
x = read_monthly('data/monthly.csv')
a = x.loc['2023-01':'2023-06', 'strength_n'].dropna()
b = x.loc['2024-01':'2024-06'].query('not flagged')['strength_n'].dropna()
print(' '.join(f'{m:02}' for m in sorted(set(a.index.month) & set(b.index.month))))
