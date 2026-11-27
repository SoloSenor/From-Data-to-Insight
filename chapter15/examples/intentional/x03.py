import pandas as pd

x = pd.DataFrame({'shift': ['A', 'A'], 'product': ['P', 'P'], 'tons': [1, 2]})
print(x.pivot(index='shift', columns='product', values='tons'))
