from mix_audit.core import read_data
print(read_data('data/pellets.csv')['strength_kg'].mean())
