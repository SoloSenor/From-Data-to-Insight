import pandas as pd
x = pd.to_datetime(['2025-06-01', '2025-06-02', '2025-06-03'])
a, b = pd.Timestamp('2025-06-01'), pd.Timestamp('2025-06-03')
print(x[(x >= a) & (x < b)].strftime('%Y-%m-%d').tolist())
