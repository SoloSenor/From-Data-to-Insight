import pandas as pd
a = pd.DataFrame({'k': ['A', 'Z'], 'kg': [20, 5]})
b = pd.DataFrame({'k': ['A', 'B']})
x = a.merge(b, on='k', how='outer', indicator=True)
for status in ['left_only', 'right_only']:
    print(status, x.loc[x['_merge'].eq(status), 'k'].tolist())
