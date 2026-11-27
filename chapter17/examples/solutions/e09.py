from quality_audit.rules import parse_utc, validate
from quality_audit.source import read_snapshot

snapshot = read_snapshot('data/batches.csv')
issues = validate(snapshot, parse_utc('2026-11-20T12:00:00Z'))
for rule in ('late_ingest', 'after_cutoff'):
    print(rule, [x.record_no for x in issues if x.rule == rule])
