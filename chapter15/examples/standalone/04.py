import pandas as pd

s = pd.Series([8, 3, 5], index=['B', 'A', 'B'])
print(list(s.groupby(level=0, sort=True).sum().items()))
print(list(s.groupby(level=0, sort=False).sum().items()))
