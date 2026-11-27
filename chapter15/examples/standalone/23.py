import pandas as pd

s = pd.DataFrame({'shift': ['A', 'A', 'B', 'B'],
                  'product': ['easy', 'hard', 'easy', 'hard'],
                  'checked': [10, 100, 100, 10], 'passed': [9, 20, 80, 1]})
s['rate'] = s['passed'] / s['checked']
print(s.pivot(index='shift', columns='product', values='rate'))
total = s.groupby('shift')[['checked', 'passed']].sum()
print((total['passed'] / total['checked']).round(4).to_dict())
