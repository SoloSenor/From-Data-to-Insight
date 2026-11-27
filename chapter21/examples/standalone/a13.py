import pandas as pd
start = pd.Timestamp('2025-06-01T01:00:00+03:30')
end = pd.Timestamp('2025-05-31T22:00:00Z')
print(int((end - start).total_seconds() / 60))
