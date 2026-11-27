import pandas as pd
a = pd.DataFrame({'k': ['A'] * 2})
b = pd.DataFrame({'k': ['A'] * 3})
print(len(a.merge(b, on='k')))
