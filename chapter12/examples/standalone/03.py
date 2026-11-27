import numpy as np

a = np.array([[2, 0], [1, 0], [5, 1]], dtype=np.int64)
print(a.ndim, a.shape, a.size, a.dtype.name)
print(len(a), a.itemsize, a.nbytes)
