import pandas as pd

df = pd.DataFrame({'x': [1, None, 3], 'y': [10, 20, None]})
print('separate:', df['x'].count(), df['y'].count())
print('paired:', df.dropna(subset=['x', 'y']).values.tolist())
