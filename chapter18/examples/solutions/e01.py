import pandas as pd
s = pd.Series([0, pd.NA, 5, 0], dtype='Int64')
print('observed zeros:', int(s.eq(0).fillna(False).sum()))
print('missing:', int(s.isna().sum()))
