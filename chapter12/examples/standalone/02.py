import numpy as np

mixed = np.array([['O001', 2], ['O002', 1]])
quantity = np.array([2, 1], dtype=np.int64)
print(mixed.dtype.kind, mixed[0, 1])
print(quantity.dtype.name, int(quantity.sum()))
