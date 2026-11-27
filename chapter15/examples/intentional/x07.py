import pandas as pd

x = pd.DataFrame({'shift': ['A', None], 'tons': [2, 3]})
print(x.groupby('shift').size().sum())
