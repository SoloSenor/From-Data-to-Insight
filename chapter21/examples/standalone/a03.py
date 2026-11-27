import pandas as pd
raw = pd.Series(['2025-03-01', '2025-02-30', ''])
dt = pd.to_datetime(raw, format='%Y-%m-%d', errors='coerce')
missing = raw.str.strip().eq('')
print(missing.tolist(), (dt.isna() & ~missing).tolist())
