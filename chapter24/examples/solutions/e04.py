from eda_audit.core import read_data, summarize
c = summarize(read_data('data/pellets.csv'), ['period'])['coverage']
print(f'{100 * (c.iloc[1] - c.iloc[0]):+.1f} percentage points')
