from mix_audit.core import read_data, summarize, weighted_mean
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
w = {'day': .5, 'night': .5}
print(*(f'{weighted_mean(s, p, w):.2f}' for p in ['baseline', 'current']))
