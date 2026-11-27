import jdatetime
import pandas as pd
x = pd.Timestamp('2025-05-31T21:00:00Z').tz_convert('Asia/Tehran')
print(jdatetime.date.fromgregorian(date=x.date()).isoformat())
