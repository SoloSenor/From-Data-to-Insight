import pandas as pd
a = pd.DataFrame({'k': ['A', 'B']})
b = pd.DataFrame({'k': ['B', 'C']})
x = a.merge(b, how='right', on='k', indicator=True)
print(list(zip(x['k'], x['_merge'])))
