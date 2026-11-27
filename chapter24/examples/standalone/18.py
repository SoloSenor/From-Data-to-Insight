from eda_audit.core import read_data, summarize
x = read_data('data/pellets.csv')
s = summarize(x, ['period', 'shift'])
for r in s.itertuples(index=False):
    print(r.period, r.shift, r.measured, r.rows, f'{r.mean_n:.1f}')
