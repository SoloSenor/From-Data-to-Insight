from mix_audit.core import read_data
x = read_data('data/pellets.csv').dropna(subset=['moisture_pct', 'strength_n'])
for key, g in [('all', x), *x.groupby('shift')]:
    r = g['moisture_pct'].corr(g['strength_n'])
    print(key, len(g), f'{r:+.3f}')
