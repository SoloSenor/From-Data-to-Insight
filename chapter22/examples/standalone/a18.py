a, b = {'iron_pct': None}, {}
for record in (a, b):
    print('iron_pct' in record, record.get('iron_pct'))
