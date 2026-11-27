from mix_audit.core import read_data
x = read_data('data/pellets.csv').query("period == 'current'")
print(f"{x['strength_n'].fillna(0).mean():.2f}")
