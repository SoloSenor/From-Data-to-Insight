import pandas as pd
a = pd.DataFrame({'k': ['A', 'Z'], 'kg': [5, 2]})
b = pd.DataFrame({'k': ['A']})
print(int(a.merge(b, on='k')['kg'].sum()))
