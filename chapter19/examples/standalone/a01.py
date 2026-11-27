import pandas as pd
x = pd.DataFrame({'sample': ['S1', 'S1', 'S2'], 'value': [7, 7, 7]})
print(x.duplicated(keep=False).tolist())
