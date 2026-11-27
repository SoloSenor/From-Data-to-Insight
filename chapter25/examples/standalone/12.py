from mix_audit.core import read_data, summarize
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
t = s.pivot(index='shift', columns='period', values='mean_n')
for k, v in (t['current'] - t['baseline']).items():
    print(k, f'{v:+.2f} N')
