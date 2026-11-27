from quality_audit.report import render_report
from quality_audit.rules import parse_utc, validate
from quality_audit.source import read_snapshot

snapshot = read_snapshot('data/batches.csv')
cutoff = parse_utc('2026-11-20T12:00:00Z')
print(render_report(snapshot, validate(snapshot, cutoff), cutoff))
