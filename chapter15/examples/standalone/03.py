import pandas as pd

df = pd.DataFrame({'shift': ['A', 'A', 'B'], 'tons': [6, 7, 8]})
out = df.groupby('shift', as_index=False)['tons'].sum()
print(out.to_dict('records'))
