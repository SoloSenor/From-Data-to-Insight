from mix_audit.core import read_data
x = read_data('data/pellets.csv').query("period == 'current'")
a = x['shift'].eq('night').mean()
b = x.dropna(subset=['strength_n'])['shift'].eq('night').mean()
print(f'registered={a:.2%}; measured={b:.2%}')
