import json
from pathlib import Path
from tempfile import TemporaryDirectory
from quality_audit.report import publish
from quality_audit.rules import parse_utc
from quality_audit.source import read_snapshot

source = Path('data/batches.csv')
with TemporaryDirectory() as tmp:
    target = Path(tmp) / 'audit'
    _ = publish(source, target, parse_utc('2026-11-20T12:00:00Z'))
    data = json.loads((target / 'lineage.json').read_text())
    print(data['rule_version'], data['action'])
    print('hash matches:', data['source_sha256'] == read_snapshot(source).digest)
