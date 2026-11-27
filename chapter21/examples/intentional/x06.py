import pandas as pd
idx = pd.to_datetime(['2025-06-01', '2025-06-03'])
print(int(pd.Series([2, 4], index=idx).resample('D').sum().iloc[1]))
