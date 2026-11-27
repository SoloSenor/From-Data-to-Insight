import pandas as pd

s = pd.DataFrame({'checked': [100, 140, 20], 'passed': [82, 122, 17]})
item_rate = s['passed'].sum() / s['checked'].sum()
shift_mean = (s['passed'] / s['checked']).mean()
print(f'pooled: {item_rate:.2%}; equal-shift: {shift_mean:.2%}')
