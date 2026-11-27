from pathlib import Path
from tempfile import TemporaryDirectory
from quality_audit.report import publish
from quality_audit.rules import parse_utc

source = Path('data/batches.csv')
before = source.read_bytes()
with TemporaryDirectory() as tmp:
    target = Path(tmp) / 'audit'
    _ = publish(source, target, parse_utc('2026-11-20T12:00:00Z'))
    print(sorted(p.name for p in target.iterdir()))
    print('raw unchanged:', before == source.read_bytes())
