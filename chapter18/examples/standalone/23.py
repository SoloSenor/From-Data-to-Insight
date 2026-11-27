import pandas as pd
s = pd.Series([8.0, 12.0, None, None])
filled = s.fillna(s.mean())
for x in [s, filled]:
    print(f'mean={x.mean():.2f}, sd0={x.std(ddof=0):.2f}, n={x.count()}')
