import pandas as pd
x = pd.Timestamp('2025-06-01 00:15').tz_localize('Asia/Tehran')
print(x.tz_convert('UTC').isoformat())
