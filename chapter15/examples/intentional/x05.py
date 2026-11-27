import pandas as pd

x = pd.Series([None, None], dtype='Int64')
print(x.groupby(['A', 'A']).sum().tolist())
