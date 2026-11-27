import pandas as pd
df = pd.DataFrame({'tool': ['X', 'X', 'X', 'Y'], 'minute': [0, 5, 40, 5],
                   'observed': [8.0, None, None, None]}).sort_values(['tool', 'minute'])
last = df['minute'].where(df['observed'].notna()).groupby(df['tool']).ffill()
candidate = df.groupby('tool')['observed'].ffill()
proxy = candidate.where(df['minute'].sub(last).le(10))
print('proxy:', proxy.astype('Float64').tolist())
