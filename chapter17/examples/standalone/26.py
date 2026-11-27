from quality_audit.report import summarize
from quality_audit.rules import parse_utc, validate
from quality_audit.source import read_snapshot

snapshot = read_snapshot('data/batches.csv')
cutoff = parse_utc('2026-11-20T12:00:00Z')
print(summarize(snapshot, validate(snapshot, cutoff)))
