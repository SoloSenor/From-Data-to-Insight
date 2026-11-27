from eda_audit.core import read_data, summarize
x = read_data('data/pellets.csv')
m = summarize(x, ['period']).set_index('period')['mean_n']
base, now = m['baseline'], m['current']
print('undefined' if base == 0 else f'{(now - base) / base:+.2%}')
