import pandas as pd

x = pd.DataFrame({'shift': ['A', 'A', 'B'], 'checked': [20, 30, 0]})
n = x.groupby('shift')['checked'].transform('sum')
print(x['checked'].div(n.where(n.gt(0))).tolist())
