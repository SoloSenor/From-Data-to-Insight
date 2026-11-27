import pandas as pd
a = pd.DataFrame({'site': ['A'], 'kg': [5]})
b = pd.DataFrame({'site': ['A'], 'name': ['North']}).set_index('site')
print(a.join(b, on='site', validate='many_to_one')['name'].tolist())
