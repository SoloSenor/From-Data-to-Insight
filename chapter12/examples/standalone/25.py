import numpy as np

x = np.array([2.9, -2.9])
print(x.astype(np.int64).tolist())
print(np.trunc(x).tolist())
