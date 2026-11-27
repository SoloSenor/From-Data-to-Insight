from mix_audit.core import read_data, summarize
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
print(f"{s.loc[s['period'].eq('baseline'), 'mean_n'].mean():.2f}")
