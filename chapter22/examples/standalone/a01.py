import pandas as pd
x = pd.read_csv('data/batches.csv', sep=';', decimal=',')
print(x['mass_kg'].iloc[0])
