import numpy as np

u = np.array([2, -1, 3])
v = np.array([1, 4, 2])
print((u * v).sum(), np.dot(u, v), u @ v)
