import pandas as pd
x = pd.Series([5], index=pd.to_datetime(['2025-06-02']))
idx = pd.date_range('2025-06-01', '2025-06-03', freq='D')
print(x.reindex(idx).isna().tolist())
