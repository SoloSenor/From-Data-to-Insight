import pandas as pd
s = pd.Series([8.0, 10.0, None])
print(f'{s.fillna(0).mean():.1f}')
