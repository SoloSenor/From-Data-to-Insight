rows = [('B001', 1), ('B001', 2), ('B002', 1)]
print('batch only unique:', len({batch for batch, _ in rows}) == len(rows))
print('distinct compound keys:', len(set(rows)))
