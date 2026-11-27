import pandas as pd

x = pd.DataFrame({'shift': ['A'], 'tons': [10]})
print(x.groupby('Shift')['tons'].sum())
