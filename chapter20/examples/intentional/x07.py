import pandas as pd
x = pd.Series([0, pd.NA], dtype='Int64')
print(int(x.fillna(0).notna().sum()))
