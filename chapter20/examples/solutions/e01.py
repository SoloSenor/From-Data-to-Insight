import pandas as pd
x = pd.DataFrame({'site': ['A', 'A'], 'month': ['Jan', 'Feb']})
print(not x.duplicated(['site', 'month']).any())
