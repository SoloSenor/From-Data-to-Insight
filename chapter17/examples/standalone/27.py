from quality_audit.rules import parse_utc, validate
from quality_audit.source import read_snapshot

snapshot = read_snapshot('data/batches.csv')
for cutoff in ('2026-11-20T12:00:00Z', '2026-11-20T14:00:00Z'):
    issues = validate(snapshot, parse_utc(cutoff))
    print(cutoff, sum(item.rule == 'after_cutoff' for item in issues))
