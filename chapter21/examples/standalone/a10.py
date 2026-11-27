import pandas as pd
x = pd.Timestamp('2024-11-03 01:30').tz_localize('America/New_York', ambiguous='NaT')
print(pd.isna(x))
