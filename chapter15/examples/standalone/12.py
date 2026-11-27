import pandas as pd

df = pd.DataFrame({'shift': ['A', None, 'B'], 'tons': [3, 7, 5]})
g = df.groupby('shift', dropna=False)
print('rows:', g.size().sum() == len(df))
print('tons:', g['tons'].sum().sum() == df['tons'].sum())
