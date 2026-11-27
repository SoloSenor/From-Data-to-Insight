row = {'used_2023': 6, 'used_2024': 4, 'serial': 'private'}
public = {k: row[k] for k in ('used_2023', 'used_2024')}
print('serial' in public, len(public))
