import pandas as pd
print(pd.Series([4, 4, 5]).duplicated(keep=False).tolist())
