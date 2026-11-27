import pandas as pd
x = pd.Series([5, None, 7])
print(x.rolling(3, min_periods=2).mean().isna().tolist())
