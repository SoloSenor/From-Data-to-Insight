import csv
from pathlib import Path
from time_audit.core import render
raw = Path('data/events.csv').read_bytes()
for cutoff in ('2025-06-05T08:00:00+03:30', '2025-06-05T12:00:00+03:30'):
    daily = render(raw, as_of=cutoff)['daily.csv']
    print(next(csv.DictReader(daily.splitlines()))['observed_kg'])
