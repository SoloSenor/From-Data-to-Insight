import pandas as pd
x = pd.DataFrame({'s': ['A', 'A'], 'm': ['Jan', 'Jan'], 'kg': [5, 8]})
w = x.pivot_table(index='s', columns='m', values='kg', aggfunc='sum')
print(int(w.loc['A', 'Jan']))
