from format_audit.core import read_samples
x = read_samples('data/samples.json',
                 ['001', '002', '003', '004', '005'])
print(x['sample_id'].is_unique)
print(not x.duplicated(['batch_id', 'sample_id']).any())
