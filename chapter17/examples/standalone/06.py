import pandas as pd

df = pd.DataFrame({'batch': ['B001', 'B001', 'B002'], 'run': [1, 2, 1]})
print('batch duplicate:', df.duplicated(['batch'], keep=False).tolist())
print('pair duplicate:', df.duplicated(['batch', 'run'], keep=False).tolist())
