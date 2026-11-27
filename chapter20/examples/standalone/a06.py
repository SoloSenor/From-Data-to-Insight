import pandas as pd
a = pd.DataFrame({'site': ['A', 'A'], 'kg': [5, 7]})
b = pd.DataFrame({'site': ['A'], 'name': ['North']})
print(a.merge(b, on='site', validate='many_to_one')['name'].tolist())
