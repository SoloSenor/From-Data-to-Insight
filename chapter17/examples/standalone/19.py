from quality_audit.rules import parse_utc, validate
from quality_audit.source import read_snapshot

source = read_snapshot('data/batches.csv')
cutoff = parse_utc('2026-11-20T12:00:00Z')
for issue in validate(source, cutoff):
    if issue.record_no in (6, 7):
        print(issue.record_no, issue.rule, issue.field)
