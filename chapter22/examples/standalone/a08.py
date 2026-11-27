import pandas as pd
total = 0.0
valid = 0
with pd.read_csv('data/batches.csv', sep=';', decimal=',',
                 usecols=['mass_kg'], chunksize=2) as reader:
    for chunk in reader:
        total += chunk['mass_kg'].sum()
        valid += chunk['mass_kg'].count()
print(valid, total if valid else 'missing')
