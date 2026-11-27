import pandas as pd

print(pd.Series(['B006', 'B006', 'B001']).duplicated().tolist())
