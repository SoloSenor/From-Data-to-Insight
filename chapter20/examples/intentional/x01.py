import pandas as pd
a = pd.DataFrame({'k': ['A']})
b = pd.DataFrame({'k': ['A', 'A']})
a.merge(b, on='k', validate='many_to_one')
