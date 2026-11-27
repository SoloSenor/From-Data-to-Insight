import pandas as pd

df = pd.DataFrame({'shift': ['A', 'A', 'B'], 'checked': [7, 14, 2]})
total = df.groupby('shift')['checked'].transform('sum')
print(df.assign(small=total.lt(10)).to_string(index=False))
