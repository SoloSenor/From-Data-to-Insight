import pandas as pd
w = pd.DataFrame({'site': ['A'], 'Jan': [4], 'Feb': [8]})
x = w.melt(id_vars='site', var_name='month', value_name='kg')
print(list(zip(x['month'], x['kg'])))
