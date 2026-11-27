from eda_audit.core import read_data
x = read_data('data/pellets.csv')
missing = x.loc[x['strength_n'].isna()]
print(list(missing[['batch_id', 'period', 'shift']].itertuples(
    index=False, name=None)))
