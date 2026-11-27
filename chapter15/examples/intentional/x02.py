import pandas as pd

s = pd.Series([4, 8])
print(s.groupby(['A', 'A']).transform(lambda g: [g.mean()]))
