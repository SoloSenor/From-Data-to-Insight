import pandas as pd
x = pd.DataFrame({'row': [1, 2], 'event': ['E1', 'E1'], 'value': [7, 7]})
print(x.duplicated().sum())
print(x.duplicated(['event', 'value']).sum())
