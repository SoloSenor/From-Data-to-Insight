from mix_audit.core import read_data
x = read_data('data/pellets.csv')
print(len(x), x.at[0, 'batch_id'], x['batch_id'].is_unique)
