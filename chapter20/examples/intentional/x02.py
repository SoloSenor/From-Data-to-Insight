import pandas as pd
x = pd.DataFrame({'s': ['A', 'A'], 'm': ['Jan', 'Jan'], 'kg': [1, 2]})
x.pivot(index='s', columns='m', values='kg')
