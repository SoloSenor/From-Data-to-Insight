from eda_audit.core import read_data, summarize
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
for p, g in s.groupby('period', sort=False):
    n = g.loc[g['shift'].eq('night'), 'rows'].iloc[0]
    print(p, f'{n / g["rows"].sum():.1%}')
