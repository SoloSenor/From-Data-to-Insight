from eda_audit.core import read_data, summarize
p = summarize(read_data('data/pellets.csv'), ['period'])
print(f'{p.mean_n.iloc[1] - p.mean_n.iloc[0]:+.2f}')
