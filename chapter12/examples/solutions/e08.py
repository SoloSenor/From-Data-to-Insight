import numpy as np

one = np.array([100], dtype=np.int8)
two = np.array([3], dtype=np.int8)
print((one.astype(np.int64) * two).tolist())
