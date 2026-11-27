import pandas as pd

x = pd.Series([1, 2, 3, 4, 5])
y = 12 - 2 * x
print(f'pearson: {x.corr(y):.2f}')
print('slope:', (y.iloc[-1] - y.iloc[0]) / 4)
