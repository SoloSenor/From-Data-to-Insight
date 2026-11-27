import pandas as pd
x = pd.date_range('2025-06-01', periods=2, freq='D')
print(int((x <= pd.Timestamp('2025-06-02')).sum()))
