import pandas as pd
s = pd.Series([7.0, 7.1, 7.2, 7.4, 12.0])
print(s.quantile([.25, .75], interpolation='linear').tolist())
