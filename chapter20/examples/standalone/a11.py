import pandas as pd
a = pd.DataFrame({'site': ['A'], 'kg': [5]})
b = pd.DataFrame({'code': ['A'], 'name': ['North']})
print(a.merge(b, left_on='site', right_on='code')['name'].tolist())
