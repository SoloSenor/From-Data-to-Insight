import pandas as pd

df = pd.DataFrame({'shift': ['A', 'A', 'A', 'B'],
                   'line': ['L1', 'L1', 'L2', 'L1'],
                   'tons': [6, 7, 8, 10]})
g = df.groupby(['shift', 'line'], sort=True)['tons'].sum()
for key, value in g.items():
    print(*key, value)
