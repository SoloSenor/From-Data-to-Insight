from eda_audit.core import read_data, summarize
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
m = s.query("shift == 'day'").set_index('period')['mean_n']
print(f'{m["current"] / m["baseline"] - 1:+.2%}')
