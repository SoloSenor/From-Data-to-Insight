from mix_audit.core import read_data, summarize
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
r = s.loc[s['missing'].idxmax()]
print(r['period'], r['shift'], int(r['missing']))
