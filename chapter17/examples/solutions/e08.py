from collections import Counter
from quality_audit.rules import count_value
from quality_audit.source import read_snapshot

rows = read_snapshot('data/batches.csv').rows
counts = Counter()
for row in rows:
    raw = row[3]
    label = 'blank' if raw == '' else 'invalid' if count_value(raw) is None else 'valid'
    counts[label] += 1
print(dict(sorted(counts.items())))
print('reconciled:', sum(counts.values()) == len(rows))
