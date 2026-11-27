from collections import Counter
from quality_audit.rules import parse_utc, validate
from quality_audit.source import read_snapshot

snapshot = read_snapshot('data/batches.csv')
issues = validate(snapshot, parse_utc('2026-11-20T12:00:00Z'))
counts = Counter(i.record_no for i in issues)
print(sorted((row, count) for row, count in counts.items() if count > 1))
