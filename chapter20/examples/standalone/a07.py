import pandas as pd
a = pd.DataFrame({'k': ['A', 'B']})
b = pd.DataFrame({'k': ['B', 'C']})
print(a.merge(b, how='inner', on='k')['k'].tolist())
