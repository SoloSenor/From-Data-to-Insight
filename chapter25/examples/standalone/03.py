import pandas as pd
from mix_audit.core import read_data
x = read_data('data/pellets.csv')
print(pd.crosstab(x['period'], x['shift']).to_string())
