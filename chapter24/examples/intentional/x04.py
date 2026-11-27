from eda_audit.core import read_data
s = read_data('data/pellets.csv').query("period == 'current'")['strength_n']
print(f'{s.count() / s.count():.1%}')
