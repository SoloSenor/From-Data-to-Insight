import pandas as pd
w = pd.DataFrame({'site': ['A'], 'Jan': pd.array([0], dtype='Int64'),
                  'Feb': pd.array([pd.NA], dtype='Int64')})
x = w.melt(id_vars='site', var_name='month', value_name='kg')
print(x.loc[x['kg'].notna(), 'month'].tolist())
