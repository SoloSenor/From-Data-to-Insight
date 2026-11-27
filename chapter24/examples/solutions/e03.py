from eda_audit.core import read_data, summarize
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
for r in s.query("shift == 'night'").itertuples(index=False):
    print(r.period, r.measured, f'{r.median_n:.1f}')
