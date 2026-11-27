import pandas as pd
x = pd.DataFrame({'s': ['A', 'A', 'B'], 'v': [5, 7, 10]})
print(x.groupby('s')['v'].mean().mean())
