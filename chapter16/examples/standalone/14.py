import pandas as pd

for name, y in [('A', [9, 10, 11]), ('B', [2, 10, 18])]:
    s = pd.Series(y)
    q = s.quantile([.25, .50, .75], interpolation='linear')
    print(name, len(s), q.loc[.50], q.loc[.75] - q.loc[.25])
