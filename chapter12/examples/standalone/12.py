import numpy as np

q = np.array([2, 1, 5], dtype=np.int64)
p = np.array([120000, 800000, 30000], dtype=np.int64)
r = np.array([0, 0, 1], dtype=np.int64)
gross = q * p
returned = r * p
print(gross.tolist(), returned.tolist())
print((gross - returned).tolist())
