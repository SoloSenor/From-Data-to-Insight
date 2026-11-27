import pandas as pd
from mix_audit.core import read_data, summarize
x = read_data('data/pellets.csv').query("period != 'current' or shift != 'day'")
s = summarize(x, ['period', 'shift']).set_index(['period', 'shift'])
r = s.loc[('current', 'day')]
print(int(r['rows']), int(r['measured']), pd.isna(r['coverage']))
