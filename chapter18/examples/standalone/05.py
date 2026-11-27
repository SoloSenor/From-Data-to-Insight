import pandas as pd
s = pd.Series([None, float('nan'), pd.NA, '', 0], dtype='object')
print(s.isna().tolist())
