import numpy as np

limit = int(np.iinfo(np.int64).max)
a = np.array([limit, 1], dtype=np.int64)
print(int(a.sum(dtype=np.int64)))
print(sum(map(int, a)))
