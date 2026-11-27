import pandas as pd
df = pd.DataFrame({'mass_g': [9, None, 11, 12], 'moisture_pct': [7, 8, None, None]})
for col in df.columns:
    missing = df[col].isna().sum()
    print(f'{col}: {missing}/{len(df)} ({missing / len(df):.0%})')
