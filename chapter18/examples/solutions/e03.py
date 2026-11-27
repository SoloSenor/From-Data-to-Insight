import pandas as pd
df = pd.DataFrame({'x': [1, None, 2], 'y': [None, None, 3]})
print(df.isna().all(axis=1).tolist())
