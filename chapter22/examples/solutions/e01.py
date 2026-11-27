import pandas as pd
x = pd.read_csv('data/batches.csv', sep=';',
                usecols=['batch_id'], dtype='string')
print(x['batch_id'].iloc[-1])
