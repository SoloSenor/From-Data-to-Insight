from source_audit.core import read_sql
print(read_sql('data/batches.sql')['mass_kg'].count())
