import pandas as pd
x = pd.DataFrame({'site': ['A', 'A'], 'month': ['Jan', 'Jan'], 'kg': [4, 8]})
try:
    x.pivot(index='site', columns='month', values='kg')
except ValueError:
    print('Repeated site/month pair')
