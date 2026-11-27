import pandas as pd
s = pd.Series([0.0, 8.0, 10.0, None])
print(f'observed mean: {s.mean():.2f}, n={s.count()}')
print(f'zero-filled mean: {s.fillna(0).mean():.2f}, n={len(s)}')
