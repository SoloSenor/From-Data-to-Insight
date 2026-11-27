from mix_audit.core import read_data, summarize
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
print(list(s.loc[s['measured'].lt(3), ['period', 'shift']]
           .itertuples(index=False, name=None)))
