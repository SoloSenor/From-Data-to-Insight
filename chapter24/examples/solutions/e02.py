from eda_audit.core import read_data
x = read_data('data/pellets.csv')
r = x.loc[x['strength_n'].idxmin()]
print(r['batch_id'], r['shift'], f'{r["strength_n"]:.0f} N')
