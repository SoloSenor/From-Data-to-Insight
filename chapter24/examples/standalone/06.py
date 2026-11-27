from eda_audit.core import read_data
s = read_data('data/pellets.csv')['strength_n']
print(f'{s.count()}/{len(s)} = {s.notna().mean():.1%}')
