import pandas as pd
a = pd.DataFrame({'k': ['A', 'A'], 'kg': [6, 4]})
b = pd.DataFrame({'k': ['A', 'A'], 'tag': ['X', 'Y']})
x = a.merge(b, on='k')
print(len(a), len(x), int(a['kg'].sum()), int(x['kg'].sum()))
