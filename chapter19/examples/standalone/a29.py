import csv
from pathlib import Path
from repeat_qc.core import render
raw = Path('data/lab_events.csv').read_bytes()
for r in csv.DictReader(render(raw)['audit.csv'].splitlines()):
    if r['row_id'] in {'R02', 'R03', 'R08', 'R09', 'R18'}:
        print(r['row_id'], r['copy_status'], r['action'])
