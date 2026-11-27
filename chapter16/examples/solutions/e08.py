import pandas as pd

x, y = pd.Series([1, 2, 3, 10]), pd.Series([2, 4, 6, 1])
print(f'{x.corr(y):.3f} {x.iloc[:3].corr(y.iloc[:3]):.3f}')
