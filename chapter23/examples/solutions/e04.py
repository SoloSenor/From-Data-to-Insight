from source_audit.core import read_sql
x = read_sql('data/batches.sql')
print(x.loc[x['mass_kg'].eq(0), 'batch_id'].tolist())
