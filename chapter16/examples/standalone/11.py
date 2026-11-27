import pandas as pd

x = pd.Series([10, 10, 20, 30])
y = pd.Series([1, 2, 3, 4])
print(x.rank().tolist())
print(f'spearman: {x.rank().corr(y.rank()):.3f}')
