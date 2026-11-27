import pandas as pd
raw = pd.Series(['8.2', '', 'bad', '0'])
parsed = pd.to_numeric(raw, errors='coerce')
print('missing token:', raw.eq('').tolist())
print('invalid number:', (raw.ne('') & parsed.isna()).tolist())
