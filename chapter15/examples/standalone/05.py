import pandas as pd

df = pd.DataFrame({'shift': ['A', None, 'A'], 'tons': [6, 8, 7]})
print('default rows:', df.groupby('shift').size().sum())
sizes = df.groupby('shift', dropna=False).size()
for key, size in sizes.items():
    print('UNKNOWN' if pd.isna(key) else key, size)
