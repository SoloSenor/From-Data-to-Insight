from quality_audit.source import read_snapshot

snapshot = read_snapshot('data/batches.csv')
print('rows:', len(snapshot.rows))
print('sha256 hex chars:', len(snapshot.digest))
print('first record ID:', snapshot.rows[0][0])
