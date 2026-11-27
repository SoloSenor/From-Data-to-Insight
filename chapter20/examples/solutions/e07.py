import pandas as pd
x = pd.Series([1], index=['A'], name='x')
y = pd.Series([2], index=['B'], name='y')
print(pd.concat([x, y], axis=1).isna().sum().to_dict())
