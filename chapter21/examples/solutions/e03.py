import pandas as pd
x = pd.Timestamp('2025-06-01 06:00').tz_localize('Asia/Tehran')
print(x.tz_convert('UTC').isoformat())
