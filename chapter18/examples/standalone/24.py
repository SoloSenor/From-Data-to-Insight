import pandas as pd
df = pd.DataFrame({'shift': ['A', 'A', 'A', 'B', 'B'], 'v': [8, 10, None, 9, None]})
groups = df.groupby('shift')['v']
median = groups.transform('median').where(groups.transform('count').ge(2))
print(df['v'].fillna(median).astype('Float64').tolist())
