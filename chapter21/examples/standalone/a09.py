import pandas as pd
x = pd.to_datetime(['2025-06-01T00:30:00+03:30',
                    '2025-05-31T21:00:00Z'], utc=True, format='ISO8601')
print(x[0] == x[1])
