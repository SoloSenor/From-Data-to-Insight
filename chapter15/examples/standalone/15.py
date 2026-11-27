import pandas as pd

df = pd.DataFrame({'shift': ['A', 'A', 'B'], 'tons': [3, 9, 0]})
total = df.groupby('shift')['tons'].transform('sum')
print(df['tons'].div(total.where(total.gt(0))).tolist())
