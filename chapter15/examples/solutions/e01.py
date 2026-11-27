import pandas as pd

df = pd.DataFrame({'shift': ['A', 'A', 'A', 'B'],
                   'line': ['L1', 'L1', 'L2', 'L1'], 'tons': [3, 5, 2, 7]})
print(df.groupby(['shift', 'line'], as_index=False)['tons'].sum())
