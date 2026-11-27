import pandas as pd
x = pd.DataFrame({'site': ['A', 'A'], 'month': ['Jan', 'Feb'], 'kg': [4, 8]})
w = x.pivot(index='site', columns='month', values='kg')
print(w.loc['A', ['Jan', 'Feb']].tolist())
