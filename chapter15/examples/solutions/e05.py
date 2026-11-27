import pandas as pd

x = pd.Series([0, None, None], dtype='Int64')
print(x.groupby(['A', 'B', 'B']).sum(min_count=1).to_dict())
