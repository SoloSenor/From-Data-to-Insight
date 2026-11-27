import pandas as pd
from eda_audit.core import read_data, summarize
x = read_data('data/pellets.csv').query("shift == 'day'")
s = summarize(x, ['period', 'shift']).set_index(['period', 'shift'])
r = s.loc[('current', 'night')]
print(int(r['rows']), pd.isna(r['coverage']), pd.isna(r['mean_n']))
