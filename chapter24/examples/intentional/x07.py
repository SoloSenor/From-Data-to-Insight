from eda_audit.core import read_data
x = read_data('data/pellets.csv').query("period == 'current'")
print(len(x.dropna(subset=['strength_n'])))
