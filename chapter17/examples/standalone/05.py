import pandas as pd

readings = pd.DataFrame({'batch': ['B001', 'B001', 'B002'], 'value': [9, 10, 8]})
print('readings:', len(readings))
print('batches:', readings['batch'].nunique())
