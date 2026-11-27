from collections import Counter
from quality_audit.source import read_snapshot

rows = read_snapshot('data/batches.csv').rows
print(dict(sorted(Counter(row[1] for row in rows).items())))
