import pandas as pd
a = pd.Series([1], dtype='int64')
b = pd.Series([1], dtype='Int64')
print(a.iloc[0] == b.iloc[0], a.dtype == b.dtype)
