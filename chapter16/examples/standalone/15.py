import pandas as pd

s = pd.Series([0, 20, None])
print('orders:', len(s), 'recorded:', s.count())
print('median:', s.median())
print('after zero fill:', s.fillna(0).median())
