from format_audit.core import read_samples
s = read_samples('data/samples.json',
                 ['001', '002', '003', '004', '005'])['iron_pct']
print(s.isna().sum(), s.eq(0).sum())
