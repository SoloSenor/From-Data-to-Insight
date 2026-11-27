from by_shift.source import read_batches

df = read_batches('data/batches.csv')
print(df.dtypes.astype(str).to_dict())
print('missing shifts:', df['shift'].isna().sum())
print('missing counts:', df['checked'].isna().sum())
