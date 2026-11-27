from mix_audit.core import read_data, summarize
s = summarize(read_data('data/pellets.csv'), ['period'])
for r in s.itertuples():
    print(r.period, r.measured, f'{r.mean_n:.2f} N')
