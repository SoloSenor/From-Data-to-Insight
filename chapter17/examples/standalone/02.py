records = [('B001', 'FINAL'), ('B002', 'PENDING'), ('B003', 'FINAL')]
export = [batch for batch, status in records if status == 'FINAL']
print('registered:', len(records), 'exported:', len(export))
print('export IDs:', export)
