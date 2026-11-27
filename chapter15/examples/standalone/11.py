import pandas as pd

df = pd.DataFrame({'shift': ['A', 'A', 'B'], 'tons': [4, 8, 5]})
out = df.groupby('shift')['tons'].agg(['count', 'std']).round(2)
print(out.to_string())
