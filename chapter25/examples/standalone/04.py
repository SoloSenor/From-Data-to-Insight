from mix_audit.core import read_data
x = read_data('data/pellets.csv')
print(x.loc[x['strength_n'].isna(), 'batch_id'].tolist())
