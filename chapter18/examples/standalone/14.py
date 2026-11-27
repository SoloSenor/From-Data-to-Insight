ids = ['001', '1']
print('distinct text:', len(set(ids)))
print('distinct after int:', len(set(map(int, ids))))
