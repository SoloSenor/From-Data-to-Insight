from eda_audit.core import read_data
x = read_data('data/pellets.csv')
p = x[['moisture_pct', 'strength_n']].dropna()
print(len(x), len(p), f'{p["moisture_pct"].corr(p["strength_n"]):+.3f}')
