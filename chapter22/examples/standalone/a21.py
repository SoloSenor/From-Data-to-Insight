from format_audit.core import read_samples
x = read_samples('data/samples.json',
                 ['001', '002', '003', '004', '005'])
y = x.loc[x['batch_id'].eq('004'), 'iron_pct']
print(y.size, y.count())
