import pandas as pd
x = pd.DataFrame({'sample': ['S1', 'S1'], 'rep': [1, 2]})
print(len(x.drop_duplicates('sample')))
