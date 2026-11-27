from quality_audit.rules import parse_utc

start = parse_utc('2026-11-18T09:00:00Z')
load = parse_utc('2026-11-18T10:00:00Z')
as_of = parse_utc('2026-11-20T12:00:00Z')
print('delay h:', (load - start).total_seconds() / 3600)
print('age h:', (as_of - start).total_seconds() / 3600)
