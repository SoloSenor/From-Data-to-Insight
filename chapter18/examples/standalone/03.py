import pandas as pd
raw = pd.Series(['0', '', 'unknown', 'N/A'])
tokens = {'': 'missing', 'unknown': 'unknown', 'N/A': 'not_applicable'}
state = raw.map(tokens).fillna('observed')
value = pd.to_numeric(raw.where(state.eq('observed')), errors='raise').astype('Float64')
print(state.tolist())
print(value.tolist())
