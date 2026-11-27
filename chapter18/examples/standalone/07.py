import pandas as pd
df = pd.DataFrame({'mass_g': [9, None, None], 'moisture_pct': [7, 8, None]})
counts = df.isna().sum(axis=1)
print('missing per row:', counts.tolist())
print('multiple gaps:', int(counts.ge(2).sum()))
