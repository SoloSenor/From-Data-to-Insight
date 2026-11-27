import pandas as pd

df = pd.DataFrame({'shift': ['A', 'A', 'B'],
                   'checked': pd.array([0, None, 8], dtype='Int64')})
g = df.groupby('shift')['checked']
print('rows:', g.size().to_dict())
print('recorded:', g.count().to_dict())
