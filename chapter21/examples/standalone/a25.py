import pandas as pd
x = pd.Series([2, 5], index=pd.to_datetime(['2025-06-01', '2025-06-02']))
print(x.rolling('1D', closed='right').sum().iloc[-1])
