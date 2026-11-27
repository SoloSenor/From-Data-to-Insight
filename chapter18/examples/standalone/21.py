import pandas as pd
df = pd.DataFrame({'mass_g': [100, None, 120], 'moisture_pct': [8, 10, None]})
for columns in [['moisture_pct'], ['mass_g', 'moisture_pct']]:
    selected = df.dropna(subset=columns)
    print(len(selected), float(selected['moisture_pct'].mean()))
