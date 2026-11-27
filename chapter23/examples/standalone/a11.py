from source_audit.core import read_sql
x = read_sql('data/batches.sql')
print(str(x['mass_kg'].dtype), x['mass_kg'].tolist())
