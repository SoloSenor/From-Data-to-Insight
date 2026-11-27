from mix_audit.core import read_data, summarize, compare
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
t = s.pivot(index='shift', columns='period', values='mean_n')
print(f"observed {compare(s)[0][0]['change_n']:+.2f}")
for k, v in (t['current'] - t['baseline']).items():
    print(k, f'{v:+.2f}')
