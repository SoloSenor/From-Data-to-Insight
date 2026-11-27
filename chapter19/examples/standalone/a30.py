import csv
from pathlib import Path
from repeat_qc.core import render
raw = Path('data/lab_events.csv').read_bytes()
for r in csv.DictReader(render(raw)['comparison.csv'].splitlines()):
    print(r['product'], r['baseline_n'], r['baseline_mean'],
          r['sensitivity_n'], r['sensitivity_mean'])
