import pandas as pd
idx = pd.to_datetime(['2025-06-01', '2025-06-02', '2025-06-06'])
x = pd.Series([1, 2, 7], index=idx)
print(x.rolling(2).sum().iloc[-1], x.rolling('2D').sum().iloc[-1])
