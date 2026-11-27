from eda_audit.core import read_data, summarize
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
total = s.groupby('period')['measured'].transform('sum')
for r, share in zip(s.itertuples(index=False), s['measured'] / total):
    print(r.period, r.shift, f'{share:.1%}')
