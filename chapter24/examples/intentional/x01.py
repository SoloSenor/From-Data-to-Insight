from eda_audit.core import read_data
x = read_data('data/pellets.csv')
print(x['strength_kg'].mean())
