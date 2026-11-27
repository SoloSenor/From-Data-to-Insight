import pandas as pd

df = pd.DataFrame({'shift': ['A'] * 3 + ['B'] * 3,
                   'tons': [3, 4, 23, 8, 9, 10]})
print(df.groupby('shift')['tons'].agg(['mean', 'median']).to_string())
