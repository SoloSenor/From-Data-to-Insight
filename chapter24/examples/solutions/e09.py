from eda_audit.core import read_data, summarize
p = summarize(read_data('data/pellets.csv'), ['period']).iloc[1]
print(f'{p.mean_n - p.median_n:+.2f} N')
