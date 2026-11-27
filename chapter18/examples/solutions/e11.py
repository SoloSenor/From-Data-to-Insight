from pathlib import Path
from clean_qc import clean
_, events = clean(Path('data/lab_batches.csv').read_bytes())
for batch, field, _, _, _, state, reason in events:
    if batch == 'B12' and field in {'mass_g', 'moisture_pct'}:
        print(field, state, reason)
