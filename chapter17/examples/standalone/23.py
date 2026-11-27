import pandas as pd
from quality_audit.source import read_snapshot

raw = pd.Series([row[4] for row in read_snapshot('data/batches.csv').rows])
time = pd.to_datetime(raw, format='%Y-%m-%dT%H:%M:%SZ', errors='coerce', utc=True)
print('valid:', time.count())
print('min:', time.min().isoformat())
print('max:', time.max().isoformat())
