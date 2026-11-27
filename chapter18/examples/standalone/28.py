from pathlib import Path
from clean_qc import clean
rows, _ = clean(Path('data/lab_batches.csv').read_bytes())
for row in rows:
    if row['batch_id'] in {'B07', 'B08', 'B09', 'B12'}:
        print(row['batch_id'], row['mass_g'] or 'NA', row['mass_state'],
              row['moisture_pct'] or 'NA', row['moisture_state'])
