from quality_audit.rules import profile
from quality_audit.source import read_snapshot

snapshot = read_snapshot('data/batches.csv')
for row in profile(snapshot):
    if row['field'] in ('line', 'passed'):
        print(row['field'], row['rows'], row['blank'], row['distinct_nonblank_raw'])
