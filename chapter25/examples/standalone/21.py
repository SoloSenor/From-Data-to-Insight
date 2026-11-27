import pandas as pd
from mix_audit.core import read_data, summarize
x = read_data('data/pellets.csv').query("batch_id == '016'")
s = summarize(x, ['period', 'shift']).set_index(['period', 'shift'])
r = s.loc[('current', 'night')]
print(int(r['rows']), int(r['measured']), r['coverage'], pd.isna(r['mean_n']))
