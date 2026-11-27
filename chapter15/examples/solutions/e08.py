import pandas as pd

x = pd.DataFrame({'checked': [5, 15], 'passed': [4, 1]})
item = x['passed'].sum() / x['checked'].sum()
batch = x['passed'].div(x['checked']).mean()
print(f'{item:.2%} {batch:.2%} {batch > item}')
