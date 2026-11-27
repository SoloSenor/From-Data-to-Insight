from quality_audit.rules import parse_utc

for text in ('2026-11-30T08:00:00Z', '2026-11-31T08:00:00Z'):
    try:
        print(parse_utc(text).isoformat())
    except ValueError:
        print('INVALID_TIMESTAMP')
