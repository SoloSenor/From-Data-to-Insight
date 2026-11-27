import pandas as pd
a = pd.DataFrame({'k': ['A', 'Z'], 'kg': [5, 3]})
b = pd.DataFrame({'k': ['A']})
x = a.merge(b, on='k', how='left', indicator=True)
print(int(x.loc[x['_merge'].eq('left_only'), 'kg'].sum()))
