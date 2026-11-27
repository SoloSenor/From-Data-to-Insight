from format_audit.core import read_batches
x = read_batches('data/batches.csv')
print(x.loc[x['mass_10g'].isna(), 'batch_id'].tolist())
