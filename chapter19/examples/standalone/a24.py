import pandas as pd
x = pd.DataFrame({'product': ['A', 'A', 'B', 'B'], 'v': [7, 9, 17, 19]})
center = x.groupby('product')['v'].transform('median')
print((x['v'] - center).tolist())
