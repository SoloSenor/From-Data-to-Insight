import pandas as pd
a = pd.DataFrame({'k': ['A', 'A'], 'kg': [4, 6]})
b = pd.DataFrame({'k': ['A', 'A']})
print(int(a.merge(b, on='k')['kg'].sum()))
