import pandas as pd

x, y = pd.Series([1, 2, 3, 4]), pd.Series([1, 3, 9, 27])
print(f'{x.corr(y):.3f} {x.rank().corr(y.rank()):.3f}')
