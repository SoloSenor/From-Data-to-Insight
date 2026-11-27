from mix_audit.core import read_data
x = read_data('data/pellets.csv').query("period == 'current'")
print(f"{x['shift'].eq('night').mean():.2%}")
