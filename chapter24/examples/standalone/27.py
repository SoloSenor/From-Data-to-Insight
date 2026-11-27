from eda_audit.core import read_data, summarize
p = summarize(read_data('data/pellets.csv'), ['period'])
for r in p.itertuples(index=False):
    print(r.period, f'mean={r.mean_n:.2f}, median={r.median_n:.2f}')
