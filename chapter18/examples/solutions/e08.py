import pandas as pd
df = pd.DataFrame({'mass': [1, None, 3], 'moisture': [8, 9, None]})
print(int(df['moisture'].count()), len(df.dropna(subset=['mass', 'moisture'])))
