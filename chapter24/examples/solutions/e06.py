from eda_audit.core import read_data
x = read_data('data/pellets.csv')
m = x[['moisture_pct', 'strength_n']].isna().any(axis=1)
print(x.loc[m, 'batch_id'].tolist())
