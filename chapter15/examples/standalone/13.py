import pandas as pd

df = pd.DataFrame({'shift': ['A', 'B', 'A'], 'tons': [4, 9, 8]},
                  index=[10, 20, 30])
g = df.groupby('shift')['tons']
print(g.agg('mean').to_dict())
print(g.transform('mean').to_dict())
