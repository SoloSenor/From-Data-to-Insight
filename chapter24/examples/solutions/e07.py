import pandas as pd
from eda_audit.core import read_data, summarize
x = read_data('data/pellets.csv').query("batch_id == '016'")
r = summarize(x, ['period']).set_index('period').loc['current']
print(int(r.rows), int(r.measured), r.coverage, pd.isna(r.mean_n))
