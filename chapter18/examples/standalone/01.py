import pandas as pd
s = pd.Series([0, pd.NA, 8], dtype='Float64')
print('missing:', s.isna().tolist())
print('observed:', s.count(), 'mean:', s.mean())
