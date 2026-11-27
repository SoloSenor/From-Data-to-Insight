import pandas as pd
from pandas.errors import MergeError
a = pd.DataFrame({'k': ['A']})
b = pd.DataFrame({'k': ['A', 'A']})
try:
    a.merge(b, on='k', validate='many_to_one')
except MergeError:
    print('Lookup key is not unique')
