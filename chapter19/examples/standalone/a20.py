import pandas as pd
s = pd.Series([6, 7, 8, 9, 19])
print(f'{((s - s.mean()) / s.std(ddof=1)).iloc[-1]:.2f}')
