from source_audit.core import read_sql
x = read_sql('data/batches.sql')
print(x[['batch_id', 'zone']].iloc[0].tolist())
