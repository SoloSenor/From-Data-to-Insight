from pathlib import Path
from clean_qc.core import clean, profile
rows, _ = clean(Path('data/lab_batches.csv').read_bytes())
_, all_rows, applicable, observed, *_ = profile(rows)[0]
print(all_rows, applicable, observed)
