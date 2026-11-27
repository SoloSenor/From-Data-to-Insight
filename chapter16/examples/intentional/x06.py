import pandas as pd

s = pd.Series([40, 60, None])
print(f'{(s >= 50).sum() / len(s):.0%}')
