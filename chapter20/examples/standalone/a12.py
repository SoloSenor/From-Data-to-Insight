import pandas as pd
a = pd.DataFrame({'k': ['A'], 'name': ['local']})
b = pd.DataFrame({'k': ['A'], 'name': ['canonical']})
x = a.merge(b, on='k', suffixes=('_local', '_ref'))
print(x.columns.tolist())
