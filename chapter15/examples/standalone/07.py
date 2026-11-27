import pandas as pd

df = pd.DataFrame({'shift': ['A', 'B'],
                   'checked': pd.array([0, None], dtype='Int64')})
g = df.groupby('shift')['checked']
print(g.sum().tolist())
print(g.sum(min_count=1).tolist())
