from mix_audit.core import read_data, summarize, weighted_mean
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
print(weighted_mean(s, 'current', {'day': .8, 'night': .8}))
