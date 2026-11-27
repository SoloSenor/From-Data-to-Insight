import pandas as pd
x = pd.DataFrame({'site': ['A', 'A'], 'month': ['Jan', 'Feb']})
print(x['site'].is_unique, not x.duplicated(['site', 'month']).any())
