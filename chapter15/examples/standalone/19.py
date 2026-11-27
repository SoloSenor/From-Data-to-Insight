import pandas as pd

df = pd.DataFrame({'checked': [2, 8], 'passed': [2, 4]})
rates = df['passed'].div(df['checked'])
weighted = rates.mul(df['checked']).sum() / df['checked'].sum()
print(f'weighted: {weighted:.1%}')
