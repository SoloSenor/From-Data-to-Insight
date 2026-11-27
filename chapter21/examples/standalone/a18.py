import pandas as pd
x = pd.Series(pd.to_datetime(['2025-05-31T21:00:00Z'], utc=True))
x = x.dt.tz_convert('Asia/Tehran')
print(x.dt.hour.tolist(), x.dt.dayofweek.tolist())
