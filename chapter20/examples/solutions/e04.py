import pandas as pd
a = pd.DataFrame({'k': ['A', 'A', 'B']})
b = pd.DataFrame({'k': ['A', 'B'], 'n': ['N', 'S']})
print(a.merge(b, on='k', validate='many_to_one')['n'].tolist())
