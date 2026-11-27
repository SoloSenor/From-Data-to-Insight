import pandas as pd

x = pd.Series([1, 2, 3, 4, 5])
y = x ** 3
print(f'pearson: {x.corr(y):.3f}')
print(f'rank correlation: {x.rank().corr(y.rank()):.3f}')
