import pandas as pd

s = pd.DataFrame({'checked': [10, 1000], 'passed': [9, 900]},
                 index=['A', 'B'])
s['rate'] = s['passed'].div(s['checked'])
print(s.to_string())
