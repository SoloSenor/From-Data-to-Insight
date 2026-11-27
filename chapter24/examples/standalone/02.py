from eda_audit.core import read_data
x = read_data('data/pellets.csv')
print(x.shape, x.loc[0, 'batch_id'], x['batch_id'].is_unique)
