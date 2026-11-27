import pandas as pd
x = pd.date_range('2025-06-01', periods=3, freq='D')
print(x[x < pd.Timestamp('2025-06-03')].strftime('%d').tolist())
