from eda_audit.core import read_data, summarize
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
m = s.pivot(index='shift', columns='period', values='mean_n')
print((m['current'] - m['baseline']).astype(float).to_dict())
