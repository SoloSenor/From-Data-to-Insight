import pandas as pd

s = pd.Series(['0', '', 'abc', '3'])
numeric = pd.to_numeric(s, errors='coerce')
print('blank:', int(s.eq('').sum()))
print('parse failures:', int((s.ne('') & numeric.isna()).sum()))
