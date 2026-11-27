import pandas as pd

q = pd.Series([10, 20, 30, 40, 50]).quantile([.25, .5, .75], interpolation='linear')
print(q.loc[.5], q.loc[.75] - q.loc[.25])
