column = ['0', '7', '', '4']
filled = sum(v != '' for v in column)
rate = filled / len(column) if column else None
print('filled:', filled, 'rows:', len(column))
print(f'field coverage: {rate:.0%}')
