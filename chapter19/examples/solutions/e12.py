import csv
from pathlib import Path
from repeat_qc.core import render
raw = Path('data/lab_events.csv').read_bytes()
rows = csv.DictReader(render(raw)['baseline.csv'].splitlines())
print([r['row_id'] for r in rows if r['screen'] == 'flagged'])
