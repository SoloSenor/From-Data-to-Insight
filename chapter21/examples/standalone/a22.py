import pandas as pd
x = pd.Series([4, 0], index=pd.to_datetime(['2025-06-01', '2025-06-03']))
g = x.resample('D').sum(min_count=1).astype('Int64')
print(g.isna().tolist(), int(g.iloc[-1]))
