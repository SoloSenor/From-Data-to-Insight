import pandas as pd
x = pd.DataFrame({'sample': ['A', 'A', 'B'], 'value': [6, 8, 10]})
print(f"{x['value'].mean():.2f}")
print(f"{x.groupby('sample')['value'].mean().mean():.2f}")
