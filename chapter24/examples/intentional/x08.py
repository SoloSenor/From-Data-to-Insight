from eda_audit.core import read_data
x = read_data('data/pellets.csv')
seen = x['strength_n'].notna()
print(f'{x.loc[seen, "shift"].eq("night").mean():.1%}')
