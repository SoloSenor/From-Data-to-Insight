import pandas as pd

x = pd.DataFrame({'eligible': [2, 3], 'batch_mean': [0.9, 0.6]})
total = x['batch_mean'].mul(x['eligible']).sum()
print(f"{total / x['eligible'].sum():.1%}")
