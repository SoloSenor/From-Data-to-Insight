import pandas as pd
x = pd.DataFrame({'event': ['E1', 'E1'], 'v': [7, 9]})
print(len(x.drop_duplicates('event')))
