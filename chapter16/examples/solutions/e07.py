import pandas as pd

s = pd.Series([0, None, 9])
print(s.count(), s.sum(min_count=1), s.median())
