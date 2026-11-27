import pandas as pd
a = pd.Timestamp('2025-05-31T21:00:00Z')
b = pd.Timestamp('2025-06-01T01:15:00+03:30')
print(int((b - a).total_seconds() / 60))
