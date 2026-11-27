import numpy as np

q = np.array([2, 1, 5, 8])
r = np.array([0, 0, 1, 0])
mask = (q >= 5) & (r > 0)
print(mask.tolist(), q[mask].tolist())
print(int(np.count_nonzero(mask)))
