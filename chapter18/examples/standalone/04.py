import pandas as pd
s = pd.Series([0, pd.NA, 8], dtype='Int64')
print('equal to zero:', s.eq(0).tolist())
print('confirmed zero:', s.eq(0).fillna(False).tolist())
print('missing:', s.isna().tolist())
