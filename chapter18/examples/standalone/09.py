import pandas as pd
df = pd.DataFrame({'shift': ['A', 'A', 'B', 'B', 'B'], 'result': [8, None, 9, 9, None]})
for shift, group in df.groupby('shift'):
    n = int(group['result'].isna().sum())
    print(f'{shift}: {n}/{len(group)} ({n / len(group):.1%})')
