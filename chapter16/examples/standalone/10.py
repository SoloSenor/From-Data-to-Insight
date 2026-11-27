import pandas as pd

x = pd.Series([1, 2, 3, 4, 30])
y = pd.Series([2, 4, 5, 8, -15])
print(f'first four: {x.iloc[:4].corr(y.iloc[:4]):.3f}')
print(f'all five: {x.corr(y):.3f}')
