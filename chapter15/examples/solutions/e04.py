import pandas as pd

x = pd.DataFrame({'shift': pd.Categorical(['B', 'B'], ['A', 'B', 'C'])})
sizes = x.groupby('shift', observed=False).size()
print(sizes.to_dict(), len(sizes) == 3)
