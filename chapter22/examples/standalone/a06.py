import pandas as pd
x = pd.read_csv('data/batches.csv', sep=';',
                usecols=['batch_id'], dtype='string')
print(x.shape, x.at[0, 'batch_id'])
