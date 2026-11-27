import pandas as pd
x = pd.Timestamp('2024-03-09 12:00', tz='America/New_York')
print((x + pd.Timedelta(hours=24)).hour, (x + pd.DateOffset(days=1)).hour)
