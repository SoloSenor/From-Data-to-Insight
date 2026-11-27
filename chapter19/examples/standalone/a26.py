import pandas as pd
x = pd.Series([7, 8, 9, 18])
print(x.clip(upper=10).tolist())
print(x.tolist())
