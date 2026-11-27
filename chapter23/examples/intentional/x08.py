import pandas as pd
left = pd.DataFrame({'id': ['001', '002']})
right = pd.DataFrame({'id': ['001'], 'n': [0]})
print(len(left.merge(right, on='id', how='inner')))
