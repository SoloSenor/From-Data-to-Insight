import pandas as pd

x = pd.Series([0, None, 8], dtype='Int64')
g = x.groupby(['A', 'A', 'A'])
rows, recorded = g.size().loc['A'], g.count().loc['A']
print(rows, recorded, rows - recorded)
