import pandas as pd
s = pd.Series(['', '2025-04-31'])
x = pd.to_datetime(s, format='%Y-%m-%d', errors='coerce')
print(s.eq('').tolist(), (x.isna() & s.ne('')).tolist())
