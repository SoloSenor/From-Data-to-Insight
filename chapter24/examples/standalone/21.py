from eda_audit.core import read_data, summarize
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
for name, g in s.groupby('period', sort=False):
    print(name, f'{(g["mean_n"] * g["measured"]).sum() / g["measured"].sum():.2f}')
