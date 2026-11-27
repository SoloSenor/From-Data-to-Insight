import pandas as pd

x = pd.Series([-2, -1, 0, 1, 2])
print(f'{x.corr(x ** 2):.3f}')
print('Zero linear correlation does not rule out curvature.')
