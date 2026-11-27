import pandas as pd
x = pd.Series([1, 4, 7])
print(int(x.rolling(2).sum().iloc[-1]))
