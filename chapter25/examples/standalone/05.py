from mix_audit.core import read_data, summarize
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
for r in s.itertuples():
    print(r.period, r.shift, f'{r.measured}/{r.rows}', f'{r.coverage:.1%}')
