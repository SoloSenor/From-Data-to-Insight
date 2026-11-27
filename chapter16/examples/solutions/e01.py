import pandas as pd

f = pd.DataFrame({'x': [1, None, 3], 'y': [None, 2, 7]})
print(f.count().tolist())
print(f.dropna().to_numpy().tolist())
