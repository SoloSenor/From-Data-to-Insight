from pathlib import Path
from clean_qc import clean
rows, events = clean(Path('data/lab_batches.csv').read_bytes())
print(rows[1]['mass_g'], rows[1]['moisture_pct'])
for batch, field, raw, unit, target, state, reason in events:
    if batch == 'B02':
        print(field, repr(raw), unit or '-', target, reason)
