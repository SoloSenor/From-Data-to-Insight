import pandas as pd
x = pd.Timestamp('2024-03-10 02:30').tz_localize('America/New_York', nonexistent='NaT')
print(pd.isna(x))
