import pandas as pd
x = pd.DataFrame({'s': ['A', 'A'], 'm': ['Jan', 'Jan'], 'kg': [4, 8]})
print(int(x.pivot_table(index='s', columns='m', values='kg').iloc[0, 0]))
