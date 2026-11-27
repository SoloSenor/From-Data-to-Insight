import pandas as pd
x = pd.Timestamp('2025-05-31T21:00:00Z')
print(x.date(), x.tz_convert('Asia/Tehran').date())
