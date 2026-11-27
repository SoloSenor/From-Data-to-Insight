from eda_audit.core import read_data, summarize
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
base = s.loc[s['period'].eq('baseline'), 'mean_n']
print(f'{base.mean():.2f}')
