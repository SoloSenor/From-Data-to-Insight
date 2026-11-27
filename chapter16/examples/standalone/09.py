import pandas as pd

x = pd.Series([1, 3, 4, 8])
y = pd.Series([5, 7, 4, 11])
for target in (y, 100 * y, -y):
    print(f'{x.corr(target):.3f}')
