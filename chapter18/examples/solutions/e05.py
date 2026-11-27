import pandas as pd
s = pd.Series(['7.2', '', 'bad'])
numbers = pd.to_numeric(s, errors='coerce')
print(s[s.ne('') & numbers.isna()].tolist())
