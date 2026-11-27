from pathlib import Path
from clean_qc.core import clean, profile
rows, _ = clean(Path('data/lab_batches.csv').read_bytes())
for group, n, eligible, observed, *_ in profile(rows):
    print(f'{group}: rows={n}, coverage={observed}/{eligible}')
