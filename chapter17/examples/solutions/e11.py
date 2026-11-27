from quality_audit.rules import count_value
from quality_audit.source import read_snapshot

rows = read_snapshot('data/batches.csv').rows
print(f'valid passed: {sum(count_value(r[3]) is not None for r in rows)}/{len(rows)}')
both = sum(all(count_value(r[i]) is not None for i in (2, 3)) for r in rows)
print(f'valid pair: {both}/{len(rows)}')
