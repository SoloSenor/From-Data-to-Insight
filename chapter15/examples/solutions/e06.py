import pandas as pd

x = pd.DataFrame({'shift': ['A', 'A', 'B', 'A'], 'tons': [2, 5, 10, 9]})
base = x.groupby('shift')['tons'].transform('median')
print((x['tons'] - base).tolist())
