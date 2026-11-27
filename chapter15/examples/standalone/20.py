import pandas as pd

checked = pd.Series([5, 0, None], dtype='Int64')
passed = pd.Series([0, 0, None], dtype='Int64')
rate = passed.div(checked.where(checked.gt(0)))
print('checked:', checked.tolist())
print('rate:', rate.tolist())
