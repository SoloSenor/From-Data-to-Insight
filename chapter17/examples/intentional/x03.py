from tempfile import TemporaryDirectory
from quality_audit.report import publish
from quality_audit.rules import parse_utc

with TemporaryDirectory() as existing:
    publish('data/batches.csv', existing, parse_utc('2026-11-20T12:00:00Z'))
