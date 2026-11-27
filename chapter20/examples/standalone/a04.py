import pandas as pd
a = pd.DataFrame({'site': ['A', 'B'], 'region': ['R1', 'R2']})
b = pd.DataFrame({'site': ['A', 'B'], 'capacity': [5, 6]})
print(a.merge(b, on='site', validate='one_to_one')['capacity'].tolist())
