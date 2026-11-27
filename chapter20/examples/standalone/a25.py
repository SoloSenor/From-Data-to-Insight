import pandas as pd
x = pd.DataFrame({'site': ['A', 'A'], 'month': ['Jan', 'Jan'], 'kg': [4, 8]})
for method in ('mean', 'sum'):
    w = x.pivot_table(index='site', columns='month', values='kg', aggfunc=method)
    print(method, float(w.loc['A', 'Jan']))
