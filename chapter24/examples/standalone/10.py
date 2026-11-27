import pandas as pd
from eda_audit.core import read_data
s = read_data('data/pellets.csv')['strength_n']
bins = pd.cut(s, [250, 300, 350, 400], right=False)
print(bins.value_counts(sort=False).tolist())
print('outside or missing:', int(bins.isna().sum()))
