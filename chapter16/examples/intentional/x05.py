import pandas as pd

print(pd.Series([10, 20, None]).fillna(0).median())
