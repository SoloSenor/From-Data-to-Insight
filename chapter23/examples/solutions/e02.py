from source_audit.core import read_sql
x = read_sql('data/batches.sql')
print(x.groupby('line_id')['mass_kg'].sum(min_count=1).to_dict())
