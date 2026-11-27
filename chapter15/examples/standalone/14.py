import pandas as pd

df = pd.DataFrame({'shift': ['A', 'A', 'B', 'B'],
                   'tons': [4, 8, None, 9]})
base = df.groupby('shift')['tons'].transform('mean')
print((df['tons'] - base).tolist())
