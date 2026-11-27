import pandas as pd
x = pd.Series([0, 0], index=pd.to_datetime(['2025-06-01', '2025-06-03']))
print(x.resample('D').sum(min_count=1).isna().tolist())
