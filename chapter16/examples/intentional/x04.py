import pandas as pd

f = pd.DataFrame({'x': [1, 2, None], 'y': [None, 3, 4]})
print(len(list(zip(f['x'].dropna(), f['y'].dropna()))))
