import pandas as pd
a = pd.DataFrame({'site': ['A']})
b = pd.DataFrame({'code': ['A']})
a.merge(b, on='site')
