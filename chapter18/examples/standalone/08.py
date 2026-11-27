import pandas as pd
df = pd.DataFrame({'mass_g': [9, None, None, 10], 'moisture_pct': [7, None, None, 8]})
mask = df.isna()
for pattern, count in mask.value_counts(sort=False).items():
    print(pattern, int(count))
