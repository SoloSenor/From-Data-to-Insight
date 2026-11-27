import pandas as pd
x = pd.DataFrame({'event': ['E1', 'E1'], 'value': [7, 8]})
print(x.drop_duplicates('event')['value'].tolist())
print(x.iloc[::-1].drop_duplicates('event')['value'].tolist())
