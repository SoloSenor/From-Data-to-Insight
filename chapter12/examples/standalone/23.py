import numpy as np

x = np.array([100], dtype=np.int8)
y = np.array([2], dtype=np.int8)
print((x * y).tolist())
print((x * y).astype(np.int64).tolist())
print((x.astype(np.int64) * y).tolist())
