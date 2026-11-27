import pandas as pd

df = pd.DataFrame({'shift': ['A', 'B', 'A'],
                   'batch': ['P01', 'P02', 'P03']})
size = df.groupby('shift')['batch'].transform('size')
print(df.loc[size.ge(2), 'batch'].tolist())
