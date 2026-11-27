from eda_audit.core import read_data
x = read_data('data/pellets.csv')
print(x[['moisture_pct', 'strength_n']].dtypes.astype(str).to_dict())
