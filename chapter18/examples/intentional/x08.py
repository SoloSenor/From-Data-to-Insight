import pandas as pd
df = pd.DataFrame({'tool': ['X', 'Y'], 'v': [8.0, None]})
value = df['v'].ffill().iloc[1]
print(value)
