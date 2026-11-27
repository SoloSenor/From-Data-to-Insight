from quality_audit.rules import parse_utc

event = parse_utc('2026-11-20T08:00:00Z')
load = parse_utc('2026-11-20T10:00:00Z')
export = parse_utc('2026-11-20T12:00:00Z')
print('arrival delay h:', (load - event).total_seconds() / 3600)
print('event age at export h:', (export - event).total_seconds() / 3600)
