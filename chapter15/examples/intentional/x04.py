import pandas as pd

x = pd.DataFrame({'shift': ['A', 'A'], 'tons': [4, 8]})
x['avg'] = x.groupby('shift')['tons'].mean()
print(x['avg'].tolist())
