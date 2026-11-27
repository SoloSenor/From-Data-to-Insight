from format_audit.core import read_metadata
x = read_metadata('data/metadata.xlsx')
print(x.loc[x['line'].eq('L2'), 'batch_id'].tolist())
