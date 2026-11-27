import pandas as pd
x = [{'batch_id': '001', 'samples': [{'n': 1}]},
     {'batch_id': '002', 'samples': []}]
print(pd.json_normalize(x, 'samples', ['batch_id'])['batch_id'].nunique())
