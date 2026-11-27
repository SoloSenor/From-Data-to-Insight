import pandas as pd
a = pd.DataFrame({'k': [pd.NA]})
b = pd.DataFrame({'k': [pd.NA]})
print(len(a.merge(b, on='k')))
