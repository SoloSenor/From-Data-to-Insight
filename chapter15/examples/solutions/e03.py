import pandas as pd

x = pd.DataFrame({'shift': ['A', None, None]})
sizes = x.groupby('shift', dropna=False).size()
print(sizes.sum(), len(x), sizes.sum() == len(x))
