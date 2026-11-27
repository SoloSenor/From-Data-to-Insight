import pandas as pd
s = pd.DataFrame({'shift': ['A', None, 'A'], 'moisture': [8, 9, None]})
print('default rows:', int(s.groupby('shift').size().sum()))
print('all rows:', int(s.groupby('shift', dropna=False).size().sum()))
