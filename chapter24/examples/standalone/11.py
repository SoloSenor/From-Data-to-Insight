from eda_audit.core import read_data
x = read_data('data/pellets.csv')
s = x.loc[x['period'].eq('current'), 'strength_n']
print(f'observed={s.mean():.2f}; zero-filled={s.fillna(0).mean():.2f}')
