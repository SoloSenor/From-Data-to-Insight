import pandas as pd

shift = pd.Categorical(['A', 'B', 'A'], categories=['A', 'B', 'C'])
df = pd.DataFrame({'shift': shift})
for observed in (True, False):
    print(observed, df.groupby('shift', observed=observed).size().to_dict())
