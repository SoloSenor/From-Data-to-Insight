from eda_audit.core import read_data, summarize
x = read_data('data/pellets.csv')
m = summarize(x, ['period']).set_index('period')['mean_n']
print(f'baseline={m["baseline"]:.2f} N; current={m["current"]:.2f} N')
print(f'change={m["current"] - m["baseline"]:+.2f} N')
