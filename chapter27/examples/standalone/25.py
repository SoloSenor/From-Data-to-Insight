row = {'month': '2024-01', 'method': 'A', 'strength_n': 296, 'internal_id': 'hidden'}
allowed = ('month', 'method', 'strength_n')
print(', '.join({key: row[key] for key in allowed}))
