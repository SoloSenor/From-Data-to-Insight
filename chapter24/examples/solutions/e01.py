from eda_audit.core import read_data, summarize
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
r = s.set_index(['period', 'shift']).loc[('current', 'night')]
print(f'{r.measured}/{r.rows} = {r.coverage:.1%}')
