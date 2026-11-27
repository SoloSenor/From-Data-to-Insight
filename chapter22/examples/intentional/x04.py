import pandas as pd
x = pd.read_csv('data/batches.csv', sep=';')
print(x.at[0, 'batch_id'])
