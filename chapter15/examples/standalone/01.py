import pandas as pd

df = pd.DataFrame({'shift': ['B', 'A', 'A'], 'tons': [8, 6, 7]})
print(df.groupby('shift', sort=True).size().to_dict())
