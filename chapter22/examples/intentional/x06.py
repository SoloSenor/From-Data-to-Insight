import pandas as pd
print(pd.Series([pd.NA], dtype='Int64').sum())
