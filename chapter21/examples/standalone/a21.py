import pandas as pd
idx = pd.to_datetime(['2025-06-01 03:00', '2025-06-01 23:59', '2025-06-02 00:00'], format='%Y-%m-%d %H:%M')
x = pd.Series([4, 6, 8], index=idx)
print(x.resample('D', closed='left', label='left').sum().tolist())
