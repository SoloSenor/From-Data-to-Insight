import pandas as pd
w = pd.DataFrame({'site': ['A'], 'Jan': [0], 'Feb': [None]})
x = w.melt(id_vars='site', value_name='kg')
print(int(x['kg'].notna().sum()))
