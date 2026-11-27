import pandas as pd
a = pd.Series([4, 8], index=['A', 'B'], name='kg')
b = pd.Series([1, 3], index=['B', 'A'], name='lots')
print(pd.concat([a, b], axis=1)['lots'].tolist())
