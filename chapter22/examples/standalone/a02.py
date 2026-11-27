import pandas as pd
x = pd.read_csv('data/batches.csv', sep=';',
                dtype={'batch_id': 'string'})
print(x['batch_id'].tolist())
