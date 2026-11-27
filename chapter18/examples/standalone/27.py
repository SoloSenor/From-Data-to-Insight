import pandas as pd
observed = pd.Series([0, pd.NA, pd.NA, pd.NA], dtype='Float64')
state = pd.Series(['observed', 'missing', 'not_applicable', 'invalid'])
flag = observed.isna() & state.eq('missing')
feature = observed.mask(flag, 8.0)
print('feature:', feature.tolist())
print('imputed:', flag.tolist())
