import pandas as pd
x = pd.DataFrame({'sample': ['S1', 'S1'], 'replicate': [1, 2]})
print(len(x.drop_duplicates('sample')))
print(len(x.drop_duplicates(['sample', 'replicate'])))
