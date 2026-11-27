import pandas as pd

df = pd.DataFrame({'checked': [10, 90], 'passed': [10, 72]})
rates = df['passed'].div(df['checked'])
print(f"item: {df['passed'].sum() / df['checked'].sum():.2%}")
print(f'batch: {rates.mean():.2%}')
