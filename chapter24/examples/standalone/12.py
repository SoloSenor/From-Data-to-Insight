from eda_audit.core import read_data, summarize
x = read_data('data/pellets.csv')
p = summarize(x, ['period'])
for r in p.itertuples(index=False):
    print(f'{r.period}: {r.measured}/{r.rows} ({r.coverage:.1%})')
