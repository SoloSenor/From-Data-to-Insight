import pandas as pd
x = pd.DataFrame({'site': ['A', 'A'], 'kg': [5, None]})
g = x.groupby('site')['kg']
print(int(g.size().iloc[0]), int(g.count().iloc[0]))
