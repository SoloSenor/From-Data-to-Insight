import pandas as pd
raw = pd.read_csv('data/monthly.csv')
print('rows', len(raw), 'measured', raw['strength_n'].count())
