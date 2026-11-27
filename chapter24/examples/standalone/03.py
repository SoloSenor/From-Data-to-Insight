from eda_audit.core import read_data
x = read_data('data/pellets.csv')
print(len(x), x['strength_n'].count(), x['strength_n'].isna().sum())
