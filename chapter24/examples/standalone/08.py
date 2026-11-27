from eda_audit.core import read_data
s = read_data('data/pellets.csv')['strength_n']
print(f'mean={s.mean():.2f}; median={s.median():.1f}')
print(f'min={s.min():.0f}; max={s.max():.0f}')
