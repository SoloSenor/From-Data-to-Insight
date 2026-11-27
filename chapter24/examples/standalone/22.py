from eda_audit.core import paired_summary, read_data
p = paired_summary(read_data('data/pellets.csv'))
for r in p.itertuples(index=False):
    print(r.shift, r.complete_pairs, f'{r.pearson_r:+.3f}')
