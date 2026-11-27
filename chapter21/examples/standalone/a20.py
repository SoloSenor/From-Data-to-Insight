import pandas as pd
x = pd.to_datetime(['2025-06-01T08:00:00Z', '2025-06-01T09:30:00Z'])
print((x[1] - x[0]).total_seconds() / 60)
