from quality_audit.source import read_snapshot

values = [row[3] for row in read_snapshot('data/batches.csv').rows]
print('blank:', values.count(''))
print('literal zero:', values.count('0'))
