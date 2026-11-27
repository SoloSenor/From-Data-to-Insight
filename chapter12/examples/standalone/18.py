import numpy as np

a = np.array([[1, 2], [3, 4]])
factor = np.array([10, 100])
print((a * factor).tolist())
print((a * factor[:, None]).tolist())
